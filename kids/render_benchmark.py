"""Bounded CPU image benchmark. No downloads, jobs or publication."""
import argparse
import json
import shutil
import time
from pathlib import Path

CASES = ((384, 640), (448, 768))
PROMPT = ('Original small amber fox with cream muzzle and teal scarf, '
          'cinematic 3D animated film still, soft lighting, forest clearing, '
          'full body, detailed materials, vertical composition')

def memory_limit_bytes():
    # Linux cgroup limit may be lower than the visible host RAM.
    try:
        value = Path('/sys/fs/cgroup/memory.max').read_text().strip()
        return int(value) if value.isdigit() else None
    except OSError:
        return None

def benchmark(binary, model, output_dir, *, binary_sha256='', model_sha256='',
              authorized_compute=False, license_reviewed=False, budget=300):
    from cpu_render import preflight, render
    if type(budget) is not int or not 30 <= budget <= 600:
        raise ValueError('Budget must be 30–600 seconds')
    dest = Path(output_dir).resolve()
    state = preflight(binary, model)
    missing = list(state['missing'])
    if not shutil.which('ffmpeg'):
        missing.append('ffmpeg')
    if not authorized_compute or not license_reviewed:
        missing.append('compute authorization or model license review')
    report = dict(status='blocked', missing=missing, memory_limit_bytes=memory_limit_bytes(),
                  cases=[], generation_verified=False, visual_quality_verified=False,
                  publish=False)
    if missing:
        return report
    dest.mkdir(parents=False, exist_ok=False)
    start = time.monotonic()
    for width, height in CASES:
        remaining = int(budget - (time.monotonic() - start))
        if remaining < 10:
            report['cases'].append(dict(width=width, height=height, status='budget_exhausted'))
            break
        case = dict(width=width, height=height, seed=42, steps=12)
        try:
            result = render(binary, model, dest / f'{width}x{height}.png', PROMPT,
                            binary_sha256=binary_sha256, model_sha256=model_sha256,
                            authorized_compute=authorized_compute, license_reviewed=license_reviewed,
                            timeout=remaining, width=width, height=height, seed=42, steps=12)
            case.update(result)
        except Exception as exc:
            case.update(status='failed', error_type=type(exc).__name__)
            report['cases'].append(case)
            break
        report['cases'].append(case)
    completed = sum(c['status'] == 'image_rendered_not_visually_reviewed' for c in report['cases'])
    report.update(status='complete' if completed == len(CASES) else 'incomplete',
                  generation_verified=completed > 0,
                  elapsed_seconds=round(time.monotonic()-start, 2))
    (dest/'report.json').write_text(json.dumps(report, indent=2), encoding='utf-8')
    return report

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('binary'); p.add_argument('model'); p.add_argument('output_dir')
    p.add_argument('--binary-sha256', default=''); p.add_argument('--model-sha256', default='')
    p.add_argument('--authorized-compute', action='store_true')
    p.add_argument('--license-reviewed', action='store_true')
    p.add_argument('--budget', type=int, default=300)
    a=p.parse_args()
    r=benchmark(**vars(a)); print(json.dumps(r, indent=2))
    raise SystemExit(0 if r['status']=='complete' else 2)

if __name__=='__main__':
    main()
