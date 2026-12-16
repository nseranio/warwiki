"""Procedural tissue textures (cellular noise): erectile tissue and fat."""
import numpy as np
from PIL import Image,ImageFilter
def worley(W,H,cell,seed,warp=.35,ax=1.0):
    r=np.random.default_rng(seed);ys,xs=np.mgrid[0:H,0:W].astype(float)
    def sm(s):
        n=r.random((int(H/s)+3,int(W/s)+3))*255
        return np.asarray(Image.fromarray(n.astype('uint8')).resize((W,H),Image.BICUBIC)).astype(float)/255-.5
    X=xs/ax+sm(cell*1.3)*cell*warp*4;Y=ys+sm(cell*1.3)*cell*warp*4
    gx=np.floor(X/cell).astype(int);gy=np.floor(Y/cell).astype(int);N=600
    px=r.random((N,N));py=r.random((N,N));vid=r.random((N,N))
    F1=np.full((H,W),1e9);F2=F1.copy();ID=np.zeros((H,W))
    for i in range(-2,3):
        for j in range(-2,3):
            a=(gy+i)%N;b=(gx+j)%N
            d=np.hypot((gx+j+px[a,b])*cell-X,(gy+i+py[a,b])*cell-Y)
            m=d<F1;F2=np.where(m,F1,np.minimum(F2,d));ID=np.where(m,vid[a,b],ID);F1=np.where(m,d,F1)
    return F1,F2,ID
def hx(c): return np.array([int(c[i:i+2],16) for i in (1,3,5)],float)
def erectile(W,H,cell,seed,thr,web='#E6A792',lac='#A8453D',lac2='#C76455'):
    """thr: array or scalar, trabecula half thickness in px"""
    F1,F2,ID=worley(W,H,cell,seed,ax=1.15);e=(F2-F1)/2
    f1b,f2b,_=worley(W,H,cell*.42,seed+9);fine=(f2b-f1b)/2
    a=np.clip((e-thr)/2.0,0,1); a=a*np.where(ID>.18,1,0)           # some cells stay solid muscle
    small=np.clip((fine-thr*.62)/1.6,0,1)*np.where(ID<=.18,1,0)*.8
    a=np.maximum(a,small)
    c=hx(lac)*(1-ID[...,None])+hx(lac2)*ID[...,None]
    out=hx(web)*(1-a[...,None])+c*a[...,None]
    # relief: light from upper left
    h=np.asarray(Image.fromarray((a*255).astype('uint8')).filter(ImageFilter.GaussianBlur(2))).astype(float)/255
    gy,gx=np.gradient(h);out+=((gx+gy)*-95)[...,None]*np.array([1,.9,.85])
    return out
