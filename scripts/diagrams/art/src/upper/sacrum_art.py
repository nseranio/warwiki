"""Clean and colour the OpenStax posterior sacrum: remove label lines, crisp ink, bone shading."""
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
src=Image.open('../../commons/openstax-sacrum.jpg').convert('L').crop((715,50,1065,500))
K=4; a=np.asarray(src.resize((350*K,450*K),Image.LANCZOS)).astype(float)
H,W=a.shape
a[1340:1800,872:]=255; a[1180:1260,1236:]=255; a[1060:1800,:62]=255
lines=[((470,0),(692,348)),((707,0),(707,222)),((1095,0),(953,162)),((1318,337),(1399,337)),((0,720),(686,433)),((0,720),(686,720)),((0,720),(686,910)),((80,1152),(446,947)),((80,1152),(446,1152)),((1100,546),(1399,640)),((1085,827),(1399,708)),((660,1228),(1236,1228))]
def samp(img,x,y):
    x=np.clip(x,0,W-1.001);y=np.clip(y,0,H-1.001);i=x.astype(int);j=y.astype(int);fx=x-i;fy=y-j
    return (img[j,i]*(1-fx)+img[j,i+1]*fx)*(1-fy)+(img[j+1,i]*(1-fx)+img[j+1,i+1]*fx)*fy
def fill(img,p,q,h=7):
    p=np.array(p,float);q=np.array(q,float);L=np.hypot(*(q-p));d=(q-p)/L;n=np.array([-d[1],d[0]]);p=p-d*4;L+=8
    us=np.arange(0,L,.5);S=np.arange(-12,13,1.0);best=None
    A=[];B=[]
    cost=np.zeros((len(S),len(us)))
    for k,s in enumerate(S):
        c=0
        for e in (1,3,5,8):
            ua=us-s*(h+e)/h*1.0; ub=us+s*(h+e)/h*1.0
            va=samp(img,p[0]+d[0]*ua-n[0]*(h+e),p[1]+d[1]*ua-n[1]*(h+e));vb=samp(img,p[0]+d[0]*ub+n[0]*(h+e),p[1]+d[1]*ub+n[1]*(h+e))
            c=c+abs(va-vb)
        c=np.convolve(c,np.ones(9)/9,'same');cost[k]=c+abs(s)*6.0
    s=S[cost.argmin(0)]; s=np.array([np.median(s[max(0,i-5):i+6]) for i in range(len(s))])
    yy,xx=np.mgrid[0:H,0:W];u=(xx-p[0])*d[0]+(yy-p[1])*d[1];t=(xx-p[0])*n[0]+(yy-p[1])*n[1]
    m=(u>=0)&(u<=L)&(abs(t)<=h); U=u[m];Tt=t[m];s_=s[np.clip((U*2).astype(int),0,len(s)-1)]
    # line through pixel with shear s across band
    ua=U-s_*(Tt+h+1)/h;ub=U+s_*(h+1-Tt)/h
    va=samp(img,p[0]+d[0]*ua-n[0]*(h+1),p[1]+d[1]*ua-n[1]*(h+1));vb=samp(img,p[0]+d[0]*ub+n[0]*(h+1),p[1]+d[1]*ub+n[1]*(h+1))
    w=(Tt+h)/(2*h); out=img.copy(); out[m]=va*(1-w)+vb*w; return out
for l in lines: a=fill(a,*l)
# bridge ink that a leader cut, inside the leader bands only
im=Image.fromarray(a.clip(0,255).astype('uint8'))
band=Image.new('L',(W,H),0);bd=ImageDraw.Draw(band)
for p,q in lines: bd.line([p,q],fill=255,width=20)
hard=im.point(lambda v:0 if v<140 else 255)
closed=hard.filter(ImageFilter.MinFilter(15)).filter(ImageFilter.MaxFilter(15)).filter(ImageFilter.GaussianBlur(1.2))
im=Image.composite(Image.fromarray(np.minimum(np.asarray(im.point(lambda v:255 if v>140 else v)),np.asarray(closed))),im,band)
d=ImageDraw.Draw(im)
for pts in [[(560,172),(600,178),(650,186),(707,189),(745,181)],[(1338,318),(1334,338),(1328,358)],[(104,668),(122,708),(140,748),(152,776)],[(1196,742),(1212,768),(1213,792)],[(1012,1206),(988,1227),(962,1247)],[(214,1066),(226,1100),(246,1142)]]:
    for (x0,y0),(x1,y1) in zip(pts,pts[1:]):
        for t in np.linspace(0,1,30):
            x=x0+(x1-x0)*t;y=y0+(y1-y0)*t;d.ellipse((x-4,y-4,x+4,y+4),fill=0)
im.save('_sacclean.png')
g=np.asarray(im.filter(ImageFilter.GaussianBlur(1.6))).astype(float)
ink=np.clip((165-g)/90,0,1); ink=ink*ink*(3-2*ink)
# silhouette
pad=Image.new('L',(W+80,H+80),255);pad.paste(Image.fromarray(np.where(g<165,0,255).astype('uint8')),(40,40))
pad=pad.filter(ImageFilter.MinFilter(21)); ImageDraw.floodfill(pad,(2,2),128)
out_=Image.fromarray(((np.asarray(pad)==128)*255).astype('uint8')).filter(ImageFilter.MaxFilter(21)).filter(ImageFilter.MaxFilter(3))
sil=(np.asarray(out_)[40:-40,40:-40]==0)|(g<150)
cut=Image.new('L',(W,H),0);cd=ImageDraw.Draw(cut)
for pts in [[(86,650),(104,668),(122,708),(140,748),(152,776),(118,792),(70,700)],[(1200,738),(1216,766),(1217,797),(1250,797),(1250,735)],[(1262,584),(1300,584),(1300,612),(1250,612)],[(975,1240),(1005,1215),(1030,1228),(990,1262)],[(968,100),(1000,100),(1000,128),(985,128)]]: cd.polygon(pts,fill=255)
sil=sil&~((np.asarray(cut)>0)&(g>150))
def blur(x,r): 
    pad_=int(r*3); y=np.pad(x,pad_,mode='constant'); z=np.asarray(Image.fromarray((y*65535/ max(1e-9,y.max())).astype('int32').astype('float32'),mode='F').filter(ImageFilter.GaussianBlur(r)) if 0 else gb(y,r)); return z[pad_:-pad_,pad_:-pad_]
def gb(y,r):
    k=np.exp(-np.arange(-int(3*r),int(3*r)+1)**2/(2*r*r));k/=k.sum();n=y.shape
    f=np.fft.rfft2(y);kx=np.zeros(n[1]);ky=np.zeros(n[0]);m=len(k)//2
    for i,v in enumerate(k): kx[(i-m)%n[1]]+=v;ky[(i-m)%n[0]]+=v
    return np.fft.irfft2(f*np.fft.rfft(kx)[None,:]*np.fft.fft(ky)[:,None],s=n)
s=sil.astype(float)
hgt=blur(s,60)*70+blur(s,18)*26-blur(ink,7)*16-blur(ink,16)*20
gy,gx=np.gradient(blur(hgt*1.0,2)); nz=1/np.sqrt(1+gx**2*6+gy**2*6); lx,ly,lz=-.45,-.6,.66
lam=(-gx*2.45*lx-gy*2.45*ly+lz)*nz
lam=(lam-.66)*1.0
ao=blur(ink,11)*.55+blur(ink,30)*.35+(1-blur(s,26))*.35
rng=np.random.default_rng(4);tex=gb(rng.standard_normal((H,W)),3);tex/=tex.std();tex2=gb(rng.standard_normal((H,W)),28);tex2/=tex2.std()
v=np.clip(.70+lam*.32-ao*.8+.012*tex+.022*tex2,0,1)
stops=[(0,(120,86,62)),(.25,(172,134,98)),(.5,(217,188,148)),(.72,(240,222,190)),(1,(254,248,232))]
rgb=np.stack([np.interp(v,[q[0] for q in stops],[q[1][c] for q in stops]) for c in range(3)],-1)
# foramina
FOR=[(402,478,46,58,-20),(410,738,52,34,0),(442,950,38,32,20),(446,1160,30,34,-20),(942,478,44,50,10),(928,726,28,40,10),(906,966,24,40,15),(892,1157,24,34,30)]
fm=Image.new('L',(W,H),0);fd=ImageDraw.Draw(fm)
for x,y,rx,ry,r in FOR:
    t=np.linspace(0,2*np.pi,40);c,s_=np.cos(np.radians(r)),np.sin(np.radians(r))
    fd.polygon([(x+rx*np.cos(q)*c-ry*np.sin(q)*s_,y+rx*np.cos(q)*s_+ry*np.sin(q)*c) for q in t],fill=255)
base=np.asarray(fm)>0
hm=np.clip(blur(np.asarray(Image.fromarray((base*255).astype('uint8')).filter(ImageFilter.MaxFilter(5))).astype(float)/255,1.2),0,1)
yy=np.mgrid[0:H,0:W][0]
hole=np.array([96,58,46.]);hole2=np.array([150,104,82.]);ss=blur(base.astype(float),9);q=np.clip(ss*1.2,0,1)[...,None]
rgb=rgb*(1-hm[...,None])+(hole2*(1-q)+hole*q)*hm[...,None]
I=np.array([59,47,46.]); rgb=rgb*(1-ink[...,None])+I*ink[...,None]
al=np.clip(blur(np.maximum(s,ink),1.0)*1.25-.1,0,1)
out=Image.fromarray(np.dstack([rgb,al*255]).clip(0,255).astype('uint8'));out.save('_sacrum.png')
out.resize((1120,1440),Image.LANCZOS).save('sacrum-posterior.webp',quality=84)
b=Image.new('RGBA',out.size,'white');b.alpha_composite(out);b.convert('RGB').save('_sacview.png')
