"""Painted tissue textures: skin surface, fat lobules, dermis, hematoma. All hand made, no outside art."""
import numpy as np, pathlib
from PIL import Image, ImageFilter
H=pathlib.Path(__file__).parent/'tmp'
def blur(a,r):
    k=int(r*3)|1; x=np.arange(-k,k+1); g=np.exp(-x*x/(2*r*r)); g/=g.sum()
    a=np.pad(a,((k,k),(k,k)),'reflect')
    a=np.apply_along_axis(lambda v:np.convolve(v,g,'valid'),0,a); return np.apply_along_axis(lambda v:np.convolve(v,g,'valid'),1,a)
def noise(h,w,r,s):
    n=blur(np.random.default_rng(s).standard_normal((h,w)),r); return n/n.std()
def vor(h,w,cell,s,sx=1,sy=1,relax=.32):
    rg=np.random.default_rng(s); P=[]
    for j in range(-2,int(h/cell/sy)+3):
        for i in range(-2,int(w/cell/sx)+3):
            P.append(((i+.5*(j%2)+rg.uniform(-relax,relax))*cell*sx,(j+rg.uniform(-relax,relax))*cell*sy))
    P=np.array(P); f1=np.full((h,w),1e9); f2=f1.copy(); idx=np.zeros((h,w),int)
    wx=noise(h,w,cell*.5,s+1)*cell*.07; wy=noise(h,w,cell*.5,s+2)*cell*.07
    R=cell*max(sx,sy)*2.2
    for k,(px,py) in enumerate(P):
        x0,x1,y0,y1=int(max(0,px-R)),int(min(w,px+R)),int(max(0,py-R)),int(min(h,py+R))
        if x0>=x1 or y0>=y1: continue
        Y,X=np.mgrid[y0:y1,x0:x1]; S=np.s_[y0:y1,x0:x1]
        d=np.hypot((X+wx[S]-px)/sx,(Y+wy[S]-py)/sy); a=f1[S];b=f2[S];c=d<a
        nb=np.where(c,a,np.minimum(b,d)); f2[S]=nb; idx[S]=np.where(c,k,idx[S]); f1[S]=np.where(c,d,a)
    return f1,f2,idx
def lerp(stops,t):
    t=np.clip(t,0,1); xs=[s[0] for s in stops]; C=np.array([[int(s[1][i:i+2],16) for i in (1,3,5)] for s in stops],float)
    return np.stack([np.interp(t,xs,C[:,i]) for i in range(3)],-1)
def save(a,n,q=86): Image.fromarray(np.clip(a,0,255).astype('uint8')).save(H/n,quality=q,method=6)
def skin(w,h,n,s=3,warm=0):
    f1,f2,_=vor(h,w,9,s,1.25,.85); e=f2-f1
    line=np.exp(-(e/1.1)**2)
    t=.5+.05*noise(h,w,80,s+5)+.03*noise(h,w,14,s+6)+.025*noise(h,w,1.2,s+7)
    Y,X=np.mgrid[0:h,0:w]; t+= .16*((X/w-.5)*.8+(Y/h-.5))
    a=lerp([(0,'#FBE4D4'),(.5,'#F4D0B8'),(1,'#E3AE92')],t)
    a=a*(1-.12*line[...,None])+np.array([176,112,88])*(.12*line[...,None])
    save(a,n)
def fat(w,h,n,cell=30,s=11):
    """Plump overlapping lobules, painted back to front with an ink edge."""
    from PIL import ImageDraw
    K=2; W,Hh=w*K,h*K; rg=np.random.default_rng(s); out=np.zeros((Hh,W,3))+np.array([214,160,88.])
    c=cell*K; pts=[]
    for j in range(-2,int(Hh/(c*.5))+3):
        for i in range(-1,int(W/(c*1.02))+2):
            pts.append(((i+.5*(j%2)+rg.uniform(-.2,.2))*c*1.02,(j+rg.uniform(-.22,.22))*c*.5))
    rg.shuffle(pts); pts.sort(key=lambda p:p[1]+rg.uniform(-c*.35,c*.35))
    for x,y in pts:
        a=c*rg.uniform(.56,.78); b=c*rg.uniform(.36,.5); th=rg.uniform(-.5,.5); R=int(a*1.2)
        x0,x1,y0,y1=max(0,int(x-R)),min(W,int(x+R)),max(0,int(y-R)),min(Hh,int(y+R))
        if x0>=x1 or y0>=y1: continue
        Y,X=np.mgrid[y0:y1,x0:x1]; u=(X-x)*np.cos(th)+(Y-y)*np.sin(th); v=-(X-x)*np.sin(th)+(Y-y)*np.cos(th)
        ang=np.arctan2(v/b,u/a); r=np.hypot(u/a,v/b)/(1+.05*np.sin(3*ang+rg.uniform(0,6)))
        dx,dy=(X-x)/a,(Y-y)/b; sh=np.clip(np.hypot(dx+.3,dy+.42)/1.5,0,1)+rg.uniform(-.06,.06)
        col=lerp([(0,'#FFF6DA'),(.3,'#FCE7B2'),(.65,'#F3CF85'),(1,'#DDA557')],sh)
        col=np.where((r>.93)[...,None],np.array([172,118,62.]),col)
        m=np.clip((1-r)*a*.8,0,1)[...,None]; S=np.s_[y0:y1,x0:x1]; out[S]=out[S]*(1-m)+col*m
    im=Image.fromarray(np.clip(out,0,255).astype('uint8')).resize((w,h),Image.LANCZOS); save(np.asarray(im,float),n)
def dermis(w,h,n,s=21,top='#EDB3A2',bot='#D98E7C'):
    Y,X=np.mgrid[0:h,0:w]; wv=noise(h,w,26,s)*10
    fib=noise(h,w,1.1,s+1); 
    # streak along wavy horizontal lines
    k=np.arange(-14,15); 
    st=np.mean([np.roll(fib,int(i),1) for i in k],0)*4
    yy=np.clip(Y+wv,0,h-1).astype(int); st=st[yy,X]
    t=Y/h*.8+.1+.055*st+.06*noise(h,w,30,s+3)
    save(lerp([(0,top),(1,bot)],t),n)
def blood(w,h,n,s=31):
    t=.5+.16*noise(h,w,12,s)+.1*noise(h,w,3,s+1); st=noise(h,w,1,s+2)
    st=np.mean([np.roll(st,i,1) for i in range(-9,10)],0)*3.2
    a=lerp([(0,'#B4282A'),(.5,'#8E1B20'),(1,'#5E0F15')],t-.05*st); save(a,n)
if __name__=='__main__':
    skin(600,670,'skin.webp'); fat(500,560,'fat.webp',22); dermis(1000,330,'dermis.webp'); blood(700,120,'blood.webp')
    print({p.name:p.stat().st_size for p in H.glob('*.webp')})
def bed(w,h,n,s=41):
    """Vascular connective tissue: dense fibres above, looser and redder below."""
    Y,X=np.mgrid[0:h,0:w]; wv=noise(h,w,22,s)*9; fib=noise(h,w,1.0,s+1)
    st=np.mean([np.roll(fib,int(i),1) for i in range(-16,17)],0)*4.4; yy=np.clip(Y+wv,0,h-1).astype(int); st=st[yy,X]
    t=Y/h*.85+.06*st+.07*noise(h,w,26,s+3)+.03*noise(h,w,2,s+4)
    save(lerp([(0,'#E7A596'),(.45,'#D98877'),(1,'#C26A5C')],t),n)
