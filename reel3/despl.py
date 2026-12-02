import numpy as np
def masks(a):
    a=a.astype(np.int16); R,G,B=a[...,0],a[...,1],a[...,2]
    red=(R>90)&(R>2*G)&(R>2*B)
    dark=(a.max(-1)<75)&(np.abs(R-B)<30)
    return red,dark
def cube_box(red,dark,prev=None):
    k=95
    up=np.zeros_like(red); dn=np.zeros_like(red)
    up[k:]=red[:-k]; dn[:-k]=red[k:]
    m=dark&up&dn
    rows=m.sum(1)
    if rows.max()<80: return prev
    # bandana band = rows around the peak
    yc=int(np.convolve(rows,np.ones(31),'same').argmax())
    band=m[max(0,yc-40):yc+40]
    xs=np.nonzero(band.any(0))[0]
    # largest contiguous x-run
    runs=np.split(xs,np.nonzero(np.diff(xs)>25)[0]+1)
    r=max(runs,key=len); x0,x1=r[0],r[-1]; w=x1-x0
    if w<120: return prev
    return (int(x0-0.01*w),int(yc-0.52*w),int(x1+0.01*w),int(yc+0.60*w))
def clean(a,box):
    red,_=masks(a)
    keep=np.zeros_like(red)
    if box:
        x0,y0,x1,y1=box; w=x1-x0; H,W=red.shape
        yy,xx=np.mgrid[0:H,0:W]
        top=y0+0.10*w; r=0.17*w
        cx=np.clip(xx,x0+r,x1-r); cy=np.clip(yy,top+r,y1-r)
        keep=((xx-cx)**2+(yy-cy)**2<=r*r)
        # badge nub, top-left
        bx,by=x0+0.18*w,top; keep|=((xx-bx)**2/(0.13*w)**2+(yy-by)**2/(0.10*w)**2)<=1
    sp=red&~keep
    # grow mask slightly to catch anti-aliased fringe
    g=sp.copy()
    for d in (1,2,3):
        g[d:]|=sp[:-d];g[:-d]|=sp[d:];g[:,d:]|=sp[:,:-d];g[:,:-d]|=sp[:,d:]
    fr=a.astype(np.int16); fringe=g&~sp&(fr[...,0]>fr[...,1]+40)&~keep
    sp=sp|fringe
    out=a.astype(np.float32)
    gray=out.mean(-1,keepdims=True)
    frost=np.array([205,222,240],np.float32)*0.6+gray*0.25+out*np.array([0,0.15,0.15],np.float32)
    out[sp]=frost[sp]
    return out.clip(0,255).astype(np.uint8),int(sp.sum())

import cv2
def cube_mask(shape,box):
    H,W=shape; keep=np.zeros((H,W),bool)
    if not box: return keep
    x0,y0,x1,y1=box; w=x1-x0
    yy,xx=np.mgrid[0:H,0:W]
    top=y0+0.10*w; r=0.17*w
    cx=np.clip(xx,x0+r,x1-r); cy=np.clip(yy,top+r,y1-r)
    keep=((xx-cx)**2+(yy-cy)**2<=r*r)
    bx,by=x0+0.18*w,top; keep|=((xx-bx)**2/(0.13*w)**2+(yy-by)**2/(0.10*w)**2)<=1
    return keep
def inpaint(a,box):
    red,_=masks(a)
    keep=cube_mask(red.shape,box)
    # shrink keep a hair so the cube edge fringe isn't kept as splash; protect arms/legs (not red anyway)
    sp=(red&~keep).astype(np.uint8)*255
    sp=cv2.dilate(sp,np.ones((9,9),np.uint8))
    sp[keep]=0
    bgr=cv2.cvtColor(a,cv2.COLOR_RGB2BGR)
    s=2
    small=cv2.resize(bgr,None,fx=1/s,fy=1/s,interpolation=cv2.INTER_AREA)
    ms=cv2.resize(sp,None,fx=1/s,fy=1/s,interpolation=cv2.INTER_NEAREST)
    fill=cv2.inpaint(small,ms,7,cv2.INPAINT_TELEA)
    fill=cv2.resize(fill,(bgr.shape[1],bgr.shape[0]),interpolation=cv2.INTER_CUBIC)
    m=cv2.GaussianBlur(sp,(0,0),2).astype(np.float32)[...,None]/255
    out=(bgr*(1-m)+fill*m).astype(np.uint8)
    return cv2.cvtColor(out,cv2.COLOR_BGR2RGB),int((sp>0).sum())

def inpaint2(a,box):
    A=a.astype(np.int16); R,G,B=A[...,0],A[...,1],A[...,2]
    red,_=masks(a)
    keep=cube_mask(red.shape,box)
    reddish=(R>G+35)&(R>B+35)
    loose=(R>G+22)&(R>B+18)
    sp=(red&~keep).astype(np.uint8)*255
    sp=cv2.dilate(sp,np.ones((13,13),np.uint8))
    sp[~loose]=0
    sp[keep]=0
    hole=sp.copy(); hole[keep]=255
    hole=cv2.dilate(hole,np.ones((5,5),np.uint8))
    bgr=cv2.cvtColor(a,cv2.COLOR_RGB2BGR); s=2
    small=cv2.resize(bgr,None,fx=1/s,fy=1/s,interpolation=cv2.INTER_AREA)
    hs=cv2.resize(hole,None,fx=1/s,fy=1/s,interpolation=cv2.INTER_NEAREST)
    fill=cv2.inpaint(small,hs,9,cv2.INPAINT_TELEA)
    fill=cv2.resize(fill,(bgr.shape[1],bgr.shape[0]),interpolation=cv2.INTER_CUBIC)
    m=cv2.GaussianBlur(sp,(0,0),1.5).astype(np.float32)[...,None]/255
    m[keep]=0
    out=(bgr*(1-m)+fill*m).astype(np.uint8)
    return cv2.cvtColor(out,cv2.COLOR_BGR2RGB),int((sp>0).sum())
