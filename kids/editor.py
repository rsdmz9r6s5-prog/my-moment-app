import subprocess, tempfile
from pathlib import Path

def render(clips, output):
    output=Path(output).resolve()
    if output.exists() or not 1<=len(clips)<=30: raise ValueError('New output and 1–30 clips required')
    with tempfile.TemporaryDirectory() as tmp:
        paths=[]
        for i,clip in enumerate(clips):
            p=Path(tmp)/f'{i}.mp4'
            subprocess.run(['ffmpeg','-nostdin','-v','error','-i',str(Path(clip).resolve()),'-map','0:v:0','-vf','scale=1080:1920:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:(oh-ih)/2,setsar=1,fps=30','-an','-c:v','libx264','-threads','2','-pix_fmt','yuv420p','-preset','fast',str(p)],check=True)
            paths.append(p)
        listing=Path(tmp)/'list.txt'; listing.write_text(''.join(f"file '{p.name}'\n" for p in paths))
        subprocess.run(['ffmpeg','-nostdin','-v','error','-n','-f','concat','-safe','1','-i',str(listing),'-c','copy','-movflags','+faststart',str(output)],check=True)

def add_audio(video, audio, output):
    output=Path(output).resolve()
    if output.exists(): raise ValueError('New output required')
    subprocess.run(['ffmpeg','-nostdin','-v','error','-n','-i',str(video),'-i',str(audio),'-map','0:v:0','-map','1:a:0','-c:v','copy','-af','apad','-c:a','aac','-b:a','128k','-shortest','-movflags','+faststart',str(output)],check=True)
