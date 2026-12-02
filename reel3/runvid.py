import sys;sys.path.insert(0,__import__('os').path.dirname(__file__))
import numpy as np,cv2,subprocess
from despl import *
src,dst=sys.argv[1],sys.argv[2]; T0=1.75
cap=cv2.VideoCapture(src); fps=cap.get(cv2.CAP_PROP_FPS); W=int(cap.get(3));H=int(cap.get(4))
p=subprocess.Popen(["ffmpeg","-nostdin","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(fps),"-i","-","-c:v","libx264","-crf","16","-pix_fmt","yuv420p","-movflags","+faststart",dst],stdin=subprocess.PIPE)
i=0;prev=None;log=[]
while True:
    ok,f=cap.read()
    if not ok or i/fps>=2.42:break
    a=cv2.cvtColor(f,cv2.COLOR_BGR2RGB)
    if i/fps>=T0:
        red,dark=masks(a);box=cube_box(red,dark,prev)
        if prev and box:
            wp,wb=prev[2]-prev[0],box[2]-box[0]
            if abs(box[1]-prev[1])>120 or abs(wb-wp)>0.12*wp: box=prev  # reject unstable detections
        prev=box;a,n=inpaint2(a,box);log.append((round(i/fps,2),box,n))
    p.stdin.write(a.tobytes());i+=1
p.stdin.close();p.wait()
for l in log:print(l)
