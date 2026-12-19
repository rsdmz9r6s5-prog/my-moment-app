"""Local generative video preflight. No downloads, paid APIs or automatic jobs."""
import json, shutil, subprocess
from pathlib import Path

def preflight(model_files):
    gpu=[]
    exe=shutil.which("nvidia-smi")
    if exe:
        p=subprocess.run([exe,"--query-gpu=name,memory.total,memory.free","--format=csv,noheader,nounits"],capture_output=True,text=True,timeout=10)
        if p.returncode==0:
            for line in p.stdout.splitlines():
                name,total,free=line.rsplit(",",2)
                gpu.append(dict(name=name.strip(),total_mib=int(total),free_mib=int(free)))
    missing=[str(p) for p in model_files if not Path(p).is_file()]
    return dict(gpu=gpu,missing_models=missing,ffmpeg=bool(shutil.which("ffmpeg")),
                status="blocked" if not gpu or missing or not model_files else "hardware_detected_not_benchmarked",
                generation_verified=False,publish=False)

def prepare(workflow_path, bindings):
    """Bind only explicit node inputs in a reviewed ComfyUI API-format workflow."""
    workflow=json.loads(Path(workflow_path).read_text(encoding="utf-8"))
    if not isinstance(workflow,dict) or not workflow:
        raise ValueError("API workflow required")
    for node in workflow.values():
        if not isinstance(node,dict) or not isinstance(node.get("class_type"),str) or not isinstance(node.get("inputs"),dict):
            raise ValueError("Invalid node")
    for node_id, field, value in bindings:
        if node_id not in workflow or field not in workflow[node_id]["inputs"]:
            raise ValueError("Unknown input")
        if field not in ("text","seed","noise_seed","width","height","length","steps","cfg","image"):
            raise ValueError("Input not allowed")
        workflow[node_id]["inputs"][field]=value
    return dict(workflow=workflow,status="prepared_not_submitted",publish=False)
