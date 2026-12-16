"""Male perineum with the skin put back, semi-transparent, so the muscles show through."""
import numpy as np;from PIL import Image,ImageFilter,ImageDraw
a=np.asarray(Image.open('male-clean.png').convert('RGB')).astype(float);H,W,_=a.shape
r,g,b=a[...,0],a[...,1],a[...,2]
skin=(r>225)&(g>190)&(b>160)&(r-b<75)&(g-b>8)|(a.min(2)>240)
m=Image.fromarray((~skin*255).astype('uint8')).filter(ImageFilter.MedianFilter(9))
# keep only the big window (drop the penis above it), fill holes
mm=np.asarray(m)>128; mm[:250]=False
d=ImageDraw.Draw(m:=Image.fromarray((mm*255).astype('uint8')));ImageDraw.floodfill(m,(2,2),128)
win=np.asarray(m)!=128
win[:262]=False
dist=np.asarray(Image.fromarray((win*255).astype('uint8')).filter(ImageFilter.GaussianBlur(34))).astype(float)/255
edge=np.asarray(Image.fromarray((win*255).astype('uint8')).filter(ImageFilter.GaussianBlur(2.5))).astype(float)/255
inside=np.clip((dist-.5)/.5,0,1)            # 0 at the rim, 1 deep inside
alpha=edge*(1-.3*inside**.8)
ys,xs=np.mgrid[0:H,0:W]
an=np.clip(1.25-np.hypot((xs-363)/30,(ys-672)/62),0,1);alpha*=1-np.clip(an*4,0,1)
col=np.array([251,222,200.])-np.clip(1-np.abs(xs-371)/260,0,1)[...,None]*np.array([3,10,14.])
out=a*(1-alpha[...,None])+col*alpha[...,None]
# erase the penis: skin continues over the mons
pen=(~skin);pen[262:]=False;pen=np.asarray(Image.fromarray((pen*255).astype('uint8')).filter(ImageFilter.MaxFilter(15)).filter(ImageFilter.GaussianBlur(4))).astype(float)/255
out=out*(1-pen[...,None])+np.array([250,219,196.])*pen[...,None]
wh=np.clip((out.min(2)-228)/22,0,1)[...,None];out=out*(1-wh)+np.array([251,225,206.])*wh
Image.fromarray(out.clip(0,255).astype('uint8')).crop((40,120,704,1080)).save('peri-skin.webp',quality=86)
