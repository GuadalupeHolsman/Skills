import cv2,numpy as np,subprocess,math,sys
src=sys.argv[2] if len(sys.argv)>2 else '/home/user/Skills/reel3/tomas/s12_190728_0.mp4'; T0=float(sys.argv[3]) if len(sys.argv)>3 else 2.54
cap=cv2.VideoCapture(src);fps=cap.get(5);frames=[]
i=0
while True:
    ok,f=cap.read()
    if not ok:break
    if i/fps>=T0-1e-6:frames.append(f if f.shape[1]==1080 else cv2.resize(f,(1080,1920),interpolation=cv2.INTER_LANCZOS4))
    i+=1
n=len(frames);print('frames',n)
# similarity transforms between consecutive frames (k -> k+1), features in upper 65%
def feat_M(a,b):
    ga=cv2.cvtColor(a,cv2.COLOR_BGR2GRAY);gb=cv2.cvtColor(b,cv2.COLOR_BGR2GRAY)
    m=np.zeros_like(ga);m[:1250]=255
    p=cv2.goodFeaturesToTrack(ga,800,0.01,8,mask=m)
    q,st,_=cv2.calcOpticalFlowPyrLK(ga,gb,p,None,winSize=(31,31),maxLevel=4)
    M,_=cv2.estimateAffinePartial2D(p[st==1],q[st==1],method=cv2.RANSAC,ransacReprojThreshold=2)
    return np.vstack([M,[0,0,1]])
Ms=[feat_M(frames[k],frames[k+1]) for k in range(n-1)]
# map from last frame back to each frame: P_k = inv(M_k) ... inv(M_{n-2})
P=[None]*n;P[-1]=np.eye(3)
for k in range(n-2,-1,-1):P[k]=np.linalg.inv(Ms[k])@P[k+1]
card=cv2.imread(__import__('os').path.join(__import__('os').path.dirname(__file__),'assets','card_clean.png'),cv2.IMREAD_UNCHANGED).astype(np.float32)
CW0=360;ch,cw=card.shape[:2];CH0=CW0*ch/cw
anchor=np.array([540,392-CH0/2,1.0])  # card centre in last frame (bottom ~392, apex ~410)
H,W=frames[0].shape[:2]
out=subprocess.Popen(["ffmpeg","-nostdin","-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s",f"{W}x{H}","-r",str(fps),"-i","-","-c:v","libx264","-crf","16","-pix_fmt","yuv420p","-movflags","+faststart",sys.argv[1]],stdin=subprocess.PIPE)
def comp(f,cx,cy,s,t,alpha=1.0):
    wpx=CW0*s;hpx=CH0*s
    # gentle 3D tilt: slight rotation sway
    ang=2.0*math.sin(t*2*math.pi*0.45)
    Mrot=cv2.getRotationMatrix2D((cw/2,ch/2),ang,wpx/cw)
    Mrot[0,2]+=cx-cw/2;Mrot[1,2]+=cy-ch/2
    warped=cv2.warpAffine(card,Mrot,(W,H),flags=cv2.INTER_LINEAR,borderValue=(0,0,0,0))
    a=warped[...,3:4]/255*alpha
    glow=cv2.GaussianBlur(warped[...,3],(0,0),max(8,34*s))/255
    glow=np.clip(glow*1.6,0,1)
    pulse=0.75+0.25*math.sin(t*2*math.pi*0.8)
    g=(glow*0.85*pulse*alpha)[...,None]
    f=f.astype(np.float32)
    f=f*(1-g)+np.array([90,190,255],np.float32)*g  # warm glow (BGR)
    # warm light pooling on the dome apex under the card
    yy,xx=np.ogrid[0:H,0:W]
    ay=cy+hpx*0.5+22*s
    spot=np.exp(-(((xx-cx)/(150*s))**2+((yy-ay)/(28*s))**2))*0.55*pulse*alpha
    f=f*(1-spot[...,None])+np.array([120,210,255],np.float32)*spot[...,None]
    f=f*(1-a)+warped[...,:3]*a
    return f.clip(0,255).astype(np.uint8)
last=None
for k,f in enumerate(frames):
    c=P[k]@anchor;s=math.sqrt(abs(np.linalg.det(P[k][:2,:2])))
    t=k/fps;bob=7*math.sin(t*2*math.pi*0.6)
    fo=comp(f,c[0],c[1]+bob*s,s,t);out.stdin.write(fo.tobytes());last=(f,c,s,t)
# 1.0 s hold on last frame (still background, card keeps floating) for the transition into scene 13
f,c,s,t0=last
for j in range(int(fps*1.0)):
    t=t0+(j+1)/fps;bob=7*math.sin(t*2*math.pi*0.6)
    out.stdin.write(comp(f,c[0],c[1]+bob*s,s,t).tobytes())
out.stdin.close();out.wait()
print('scales',[round(math.sqrt(abs(np.linalg.det(P[k][:2,:2]))),2) for k in range(0,n,10)])
