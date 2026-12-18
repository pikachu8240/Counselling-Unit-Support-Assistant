import json,sys,subprocess,bisect
from PIL import Image
n=sys.argv[1]; out=sys.argv[2]
fr=json.load(open(f'/tmp/vid/f_{n}.json'))
with open(f'/tmp/vid/l_{n}.txt','w') as f:
    for i,(p,t) in enumerate(fr):
        d=(fr[i+1][1]-t) if i+1<len(fr) else 0.5
        f.write(f"file '{p}'\nduration {d:.3f}\n")
    f.write(f"file '{fr[-1][0]}'\n")
subprocess.check_call(["ffmpeg","-y","-loglevel","error","-f","concat","-safe","0","-i",f"/tmp/vid/l_{n}.txt","-fps_mode","cfr","-r","30","-vf","format=yuv420p","-c:v","libx264","-preset","medium","-crf","19","-movflags","+faststart",out])
ts=[t for _,t in fr]; T=ts[-1]
sel=[fr[min(bisect.bisect_left(ts,k*T/20),len(fr)-1)][0] for k in range(20)]
w,h=480,270; sh=Image.new('RGB',(w*5,h*4))
for j,f in enumerate(sel): sh.paste(Image.open(f).resize((w,h)),((j%5)*w,(j//5)*h))
sh.save(f'/tmp/vid/sheet_{n}.png')
