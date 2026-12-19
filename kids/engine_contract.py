"""Local-first animation contract; no external service calls."""
import math
def plan(scenes, backend="cpu_animation"):
    if backend not in ("cpu_animation","blender","local_comfyui"):
        raise ValueError("Unsupported backend")
    if not isinstance(scenes,list) or not 1<=len(scenes)<=30:
        raise ValueError("Invalid scene count")
    timeline=[]; cursor=0; ids=set()
    for s in scenes:
        key=s["id"]; seconds=s["seconds"]
        if not isinstance(key,str) or not key.strip() or key in ids:
            raise ValueError("Unique scene IDs required")
        if type(seconds) not in (int,float) or not math.isfinite(seconds) or not 0<seconds<=15:
            raise ValueError("Invalid duration")
        for field in ("character_id","action","setting","camera"):
            if not isinstance(s.get(field),str) or not s[field].strip():
                raise ValueError("Missing "+field)
        frames=round(seconds*30)
        if frames<1: raise ValueError("Scene too short")
        ids.add(key)
        timeline.append(dict(s,start_frame=cursor,end_frame=cursor+frames))
        cursor+=frames
    if cursor>180*30: raise ValueError("Research limit")
    return dict(backend=backend,width=1080,height=1920,fps=30,frames=cursor,scenes=timeline,
                status="planned_not_rendered",publish=False)
