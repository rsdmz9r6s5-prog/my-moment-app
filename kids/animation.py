"""Backend-independent motion sampling. No rendering or AI generation claims."""
import math

def sample(keys, frame):
    if not keys or type(frame) is not int or frame<0:
        raise ValueError("Invalid timeline")
    previous=-1
    for k in keys:
        if type(k["frame"]) is not int or k["frame"]<=previous:
            raise ValueError("Frames must increase")
        if any(type(k[f]) not in (int,float) or not math.isfinite(k[f]) for f in ("x","y","scale","rotation")) or k["scale"]<=0:
            raise ValueError("Invalid transform")
        previous=k["frame"]
    if frame<=keys[0]["frame"]: return dict(keys[0],frame=frame)
    if frame>=keys[-1]["frame"]: return dict(keys[-1],frame=frame)
    for a,b in zip(keys,keys[1:]):
        if a["frame"]<=frame<b["frame"]:
            t=(frame-a["frame"])/(b["frame"]-a["frame"])
            t=t*t*(3-2*t)
            return dict(frame=frame,**{f:a[f]+(b[f]-a[f])*t for f in ("x","y","scale","rotation")},expression=a.get("expression","neutral"))

def character_registry(characters):
    result={}
    for c in characters:
        key=c["id"]
        if not isinstance(key,str) or not key.strip() or key in result:
            raise ValueError("Unique character ID required")
        for field in ("appearance","asset"):
            if not isinstance(c.get(field),str) or not c[field].strip():
                raise ValueError("Missing "+field)
        result[key]=dict(c)
    return result
