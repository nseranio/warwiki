import numpy as np,colorsys
from PIL import Image
k=Image.open('../../servier/raw/Rein_beau.png');a=np.asarray(k).astype(float)
for p in [(258,440),(255,400),(250,360),(240,300),(120,200),(60,300),(180,120)]: print(p,a[p[1],p[0]])
k.save('kidney-right.webp',quality=92,lossless=False,alpha_quality=95)
k.transpose(Image.FLIP_LEFT_RIGHT).save('kidney-left.webp',quality=92,alpha_quality=95)
from PIL import ImageDraw,ImageFilter
full=Image.open('../../servier/raw/vessie.png');fa=np.asarray(full).astype(int)
light=((fa[...,:3].sum(-1)>330)&(fa[...,3]>40)).astype('uint8')*255
def region(seed):
    t=Image.fromarray(light).copy();ImageDraw.floodfill(t,seed,77);return np.asarray(t)==77
stub=region((195,100))|region((668,100));dome=region((427,300))
print('stub',stub.sum(),'dome',dome.sum())
dil=lambda m,k:np.asarray(Image.fromarray((m*255).astype('uint8')).filter(ImageFilter.MaxFilter(k)))>0
kill=dil(stub,7)&~dil(dome,3)
fa[...,3]=np.where(kill,0,fa[...,3]);fa[:232,:,3]=0
A=Image.fromarray(fa[...,3].astype('uint8'));op=np.asarray(A.filter(ImageFilter.MinFilter(11)).filter(ImageFilter.MaxFilter(11)))
fa[:560,:,3]=np.minimum(fa[:560,:,3],op[:560])
al=Image.fromarray(((fa[...,3]>30)*255).astype('uint8')).copy();ImageDraw.floodfill(al,(427,700),77)
fa[...,3]=np.where(np.asarray(al)==77,fa[...,3],0)
full=Image.fromarray(fa.astype('uint8'));b=full.crop((60,225,804,1262))
c=np.asarray(b).astype(float)/255;rgb=c[...,:3]
mx=rgb.max(-1);mn=rgb.min(-1);v=mx;s=np.where(mx>0,(mx-mn)/np.maximum(mx,1e-6),0)
# muted: pull saturation down and warm the hue (pink -> rose/tan)
gray=rgb.mean(-1,keepdims=True)
out=gray+(rgb-gray)*.62
out=out*np.array([1.0,.97,.90])+np.array([.0,.012,.0])
out=np.clip(out*.97+.02,0,1)
Image.fromarray(np.dstack([out,c[...,3]]).__mul__(255).clip(0,255).astype('uint8')).resize((520,725),Image.LANCZOS).save('bladder.webp',quality=88,alpha_quality=95)
print(b.size)
