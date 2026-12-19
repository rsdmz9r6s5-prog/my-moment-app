"""Bounded local SD 1.x image research adapter. Requires a trusted CPU-only build.
No model downloads, cloud calls, scheduled jobs, or publication."""
import hashlib, json, os, shutil, subprocess, tempfile, time
from pathlib import Path

def sha(path):
    with Path(path).open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()

def preflight(binary, model):
    b, m = Path(binary), Path(model)
    missing = []
    if not b.is_file() or not os.access(b, os.X_OK):
        missing.append("sd-cli")
    if not m.is_file():
        missing.append("model")
    if not shutil.which("ffprobe"):
        missing.append("ffprobe")
    return {"status": "blocked" if missing else "files_present_not_benchmarked",
            "missing": missing, "generation_verified": False, "publish": False}

def command(binary, model, output, prompt, *, seed=42, width=384, height=640, steps=12):
    if not isinstance(prompt, str) or not 1 <= len(prompt.strip()) <= 2000:
        raise ValueError("Invalid prompt")
    if any(type(x) is not int for x in (seed, width, height, steps)):
        raise ValueError("Integer settings required")
    if not (0 <= seed < 2**31 and 256 <= width <= 768 and 256 <= height <= 768
            and width % 64 == height % 64 == 0 and 1 <= steps <= 20):
        raise ValueError("Outside bounded research settings")
    return [str(Path(binary).resolve()), "-m", str(Path(model).resolve()),
            "-p", prompt, "-o", str(output), "-W", str(width), "-H", str(height),
            "--seed", str(seed), "--steps", str(steps), "-t", "2"]

def render(binary, model, output, prompt, *, binary_sha256, model_sha256,
           license_reviewed=False, authorized_compute=False, timeout=300, **settings):
    if authorized_compute is not True or license_reviewed is not True:
        raise ValueError("Authorized compute and model license review required")
    if type(timeout) is not int or not 1 <= timeout <= 600:
        raise ValueError("Bounded timeout required")
    if preflight(binary, model)["missing"]:
        raise ValueError("Local dependencies unavailable")
    if sha(binary) != binary_sha256 or sha(model) != model_sha256:
        raise ValueError("Dependency hash mismatch")
    output = Path(output).resolve()
    if output.exists() or output.suffix.lower() != ".png" or not output.parent.is_dir():
        raise ValueError("New PNG in an existing directory required")
    start = time.monotonic()
    with tempfile.TemporaryDirectory(dir=output.parent) as work:
        target = Path(work) / "result.png"
        args = command(binary, model, target, prompt, **settings)
        with (Path(work) / "run.log").open("wb") as log:
            subprocess.run(args, cwd=work, stdout=log, stderr=subprocess.STDOUT,
                           stdin=subprocess.DEVNULL, timeout=timeout, check=True)
        if not target.is_file() or not 0 < target.stat().st_size <= 25_000_000:
            raise ValueError("Missing or oversized output")
        probe = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0",
                                "-show_entries", "stream=codec_name,width,height",
                                "-of", "json", str(target)], capture_output=True,
                               text=True, timeout=15, check=True)
        streams = json.loads(probe.stdout)["streams"]
        if len(streams) != 1 or streams[0] != {"codec_name": "png",
                 "width": settings.get("width", 384), "height": settings.get("height", 640)}:
            raise ValueError("Unexpected output format or dimensions")
        subprocess.run(["ffmpeg", "-v", "error", "-xerror", "-i", str(target),
                        "-f", "null", "-"], timeout=15, check=True)
        os.link(target, output)
    return {"status": "image_rendered_not_visually_reviewed",
            "seconds": round(time.monotonic()-start, 2), "output_sha256": sha(output),
            "model_sha256": model_sha256, "binary_sha256": binary_sha256,
            "visual_quality_verified": False, "publish": False}
