"""Deterministic original-character storyboard prompts, not identity verification."""
import hashlib
import json
import re

def field(obj, name, max_len=240):
    value=obj.get(name)
    if not isinstance(value,str) or not 1<=len(value.strip())<=max_len:
        raise ValueError("Invalid "+name)
    return " ".join(value.split())

def build(character, scenes, seed=42):
    if type(seed) is not int or not 0<=seed<2**31:
        raise ValueError("Invalid seed")
    if not isinstance(scenes,list) or not 1<=len(scenes)<=12:
        raise ValueError("1–12 scenes required")
    identity={k:field(character,k) for k in ("species","fur","eyes","outfit","markings")}
    key=field(character,"id",64)
    fingerprint=hashlib.sha256(json.dumps(identity,sort_keys=True).encode()).hexdigest()
    style="original cinematic 3D animated film still, detailed materials, soft natural lighting, vertical composition"
    rows=[]; seen=set()
    for s in scenes:
        sid=field(s,"id",64)
        if not re.fullmatch(r"[A-Za-z0-9_-]+",sid) or sid in seen:
            raise ValueError("Unique safe scene ID required")
        seen.add(sid)
        detail={k:field(s,k) for k in ("action","setting","camera","emotion")}
        prompt=", ".join([*identity.values(),*detail.values(),style])
        if len(prompt)>2000: raise ValueError("Prompt exceeds renderer limit")
        rows.append(dict(id=sid,character_id=key,identity_sha256=fingerprint,prompt=prompt,seed=seed,**detail))
    return dict(character=identity,character_id=key,scenes=rows,
                status="prompt_plan_not_generated",identity_verified=False,
                motion_verified=False,publish=False)
