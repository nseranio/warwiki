"""Edge-directed removal of printed leader lines: join the two banks along the direction that matches best."""
import numpy as np
from PIL import Image,ImageFilter
def fixline(im,seg,h=6,R=14):
    (x0,y0),(x1,y1)=seg; vert=abs(y1-y0)>abs(x1-x0)
    J=im.transpose(1,0,2).copy() if vert else im.copy()
    if vert: x0,y0,x1,y1=y0,x0,y1,x1
    if x1<x0: x0,y0,x1,y1=x1,y1,x0,y0
    n=J.shape[1]; xs=np.arange(max(int(x0)-5,0),min(int(x1)+5,n-1)+1); c=y0+(y1-y0)*((xs-x0)/max(1,x1-x0))
    up=np.round(c-h).astype(int); dn=np.round(c+h).astype(int)
    def samp(bank,sgn,x):
        x=np.clip(x,0,n-1); xi=np.clip(np.interp(x,xs,np.arange(len(xs))).round().astype(int),0,len(xs)-1)
        return np.stack([J[np.clip(bank[xi]+sgn*k,0,J.shape[0]-1),x.astype(int)] for k in range(3)],0)
    ds=np.arange(-R,R+1)
    cost=np.array([np.abs(samp(up,-1,xs+d)-samp(dn,1,xs-d)).sum((0,2)) for d in ds]); ker=np.ones(11)/11
    cost=np.array([np.convolve(np.pad(r,5,'edge'),ker,'valid') for r in cost])+np.abs(ds)[:,None]*3.0
    D=ds[cost.argmin(0)].astype(float); D=np.array([np.median(D[max(0,i-4):i+5]) for i in range(len(D))]); D=np.convolve(np.pad(D,3,'edge'),np.ones(7)/7,'valid')
    K=J.copy()
    for i,x in enumerate(xs):
        for y in range(up[i],dn[i]+1):
            if not 0<=y<J.shape[0]: continue
            u=(y-up[i])/(dn[i]-up[i]); d=D[i]
            def g(bank,q):
                q=min(max(q,0),n-1.001); f=q-int(q); j=min(max(int(round(q))-xs[0],0),len(xs)-1)
                r=min(max(bank[j],0),J.shape[0]-1); return J[r,int(q)]*(1-f)+J[r,int(q)+1]*f
            K[y,x]=g(up,x+2*u*d)*(1-u)+g(dn,x-2*(1-u)*d)*u
    return K.transpose(1,0,2) if vert else K
def linemask(orig,thr=70,grow=9):
    dark=(orig.max(2)<thr)&(orig.max(2)-orig.min(2)<25)
    return np.asarray(Image.fromarray((dark*255).astype('uint8')).filter(ImageFilter.MaxFilter(grow)).filter(ImageFilter.GaussianBlur(1.1))).astype(float)/255
