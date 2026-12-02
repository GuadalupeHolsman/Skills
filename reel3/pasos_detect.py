"""Detect foot plants per character from picture (feet = dark pixels under the coloured cube)."""
import cv2,numpy as np,sys,json
def frames(src,a,d):
    cap=cv2.VideoCapture(src);sf=cap.get(5);out=[];i=0
    while True:
        ok,f=cap.read()
        if not ok:break
        t=i/sf;i+=1
        if a<=t<a+d:out.append((t-a,cv2.resize(f,(1080,1920))))
    return out,sf
def mask_red(h):  # YouTube
    return cv2.inRange(h,(0,150,90),(8,255,255))|cv2.inRange(h,(172,150,90),(180,255,255))
def mask_ig(h):   # Instagram purple-pink-orange
    return cv2.inRange(h,(135,90,90),(171,255,255))
def track(fr,mfn,ymin=0):
    res=[]
    for t,f in fr:
        h=cv2.cvtColor(f,cv2.COLOR_BGR2HSV);m=mfn(h);m[:ymin]=0
        m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((5,5),np.uint8))
        n,lab,st,_=cv2.connectedComponentsWithStats(m)
        if n<2:res.append((t,None));continue
        k=1+np.argmax(st[1:,4]);x,y,w,hh,area=st[k]
        if area<400:res.append((t,None));continue
        x0,x1=x-int(.1*w),x+w+int(.1*w);ya,yb=y+hh,min(1919,y+hh+int(.7*hh))
        g=f[ya:min(1919,y+hh+int(1.0*hh)),max(0,x0):x1].max(-1)<70
        cx=(x1-x0)//2;feet=[]
        for half in (g[:,:cx],g[:,cx:]):
            ys=np.nonzero(half.any(1))[0]
            feet.append((ys.max()/hh) if len(ys) else np.nan)
        res.append((t,(feet,hh)))
    return res
def plants(res,prom=0.12):
    from scipy.signal import find_peaks
    ev=[]
    for side in (0,1):
        s=np.array([r[1][0][side] if r[1] else np.nan for r in res],float);ts=np.array([r[0] for r in res])
        if np.isnan(s).mean()>0.5 or np.nanstd(s)<0.03: continue   # foot not visible / not moving
        s=np.where(np.isnan(s),np.nanmedian(s),s);s=np.convolve(s,[.25,.5,.25],'same')
        pk,_=find_peaks(s,prominence=prom,distance=5)
        ev+= [round(float(ts[i]),3) for i in pk]
    return sorted(ev)
def plants_old(res,thr=0.06):
    ev=[]
    for side in (0,1):
        s=np.array([r[1][0][side] if r[1] else np.nan for r in res]);ts=np.array([r[0] for r in res])
        s=np.where(np.isnan(s),np.nanmedian(s),s);s=np.convolve(s,[.25,.5,.25],'same')
        top=np.maximum.accumulate(s)  # not used
        lifted=False;base=s[0]
        for i in range(1,len(s)):
            base=max(base*0.98+s[i]*0.02,s[i]) if not lifted else base
            if not lifted and s[i]<base-thr: lifted=True
            elif lifted and s[i]>=base-thr*0.35:
                ev.append(round(float(ts[i]),3));lifted=False;base=s[i]
    return sorted(ev)
if __name__=="__main__":
    src,a,d=sys.argv[1],float(sys.argv[2]),float(sys.argv[3])
    fr,sf=frames(src,a,d);out={}
    for name,fn in (("youtube",mask_red),("instagram",mask_ig)):
        out[name]=plants(track(fr,fn,ymin=700))
    allp=sorted(sum(out.values(),[]));merged=[]
    for t in allp:
        if not merged or t-merged[-1]>0.07: merged.append(t)
    out["todos"]=merged
    print(json.dumps(out))
