"""Pelvic floor from above (Brodel, in Kelly, Operative Gynecology 1906, public domain): remove lettering and
the two yellow rods, recolour to tissue tones -> floor.webp. Coordinates are in the 1500x900 crop."""
import numpy as np,pathlib
from PIL import Image,ImageFilter,ImageDraw
H=pathlib.Path(__file__).parent
src=Image.open(H/'../../commons/cand/opgyn1906.jpg').convert('RGB')
OX,OY=300,500
a=np.array(src.crop((OX,OY,OX+1500,OY+900))).astype(float)
h,w=a.shape[:2];L=a.mean(-1)
# grid coords in my reference sheet were original-150, so crop = grid-150 (x) and grid-350 (y)
g=lambda x,y:(x-150,y-350)
mask=np.zeros((h,w),bool)
rod=((a[...,0]+a[...,1])/2-a[...,2]>48)&(a[...,1]>110)
rod=np.array(Image.fromarray(rod.astype('uint8')*255).filter(ImageFilter.MaxFilter(9)))>0
mask|=rod
med=np.array(Image.fromarray(L.astype('uint8')).filter(ImageFilter.MedianFilter(15))).astype(float)
def poly_mask(polys):
    im=Image.new('L',(w,h),0);d=ImageDraw.Draw(im)
    for p in polys: d.polygon([g(*q) for q in p],fill=255)
    return np.array(im)>0
boxes=poly_mask([[(750,460),(995,460),(995,515),(750,515)],[(745,670),(805,670),(805,715),(745,715)],[(675,805),(770,805),(770,860),(675,860)],[(655,1035),(755,1035),(755,1090),(655,1090)],
 [(395,1170),(452,1172),(648,735),(592,722)],[(990,738),(1102,738),(1245,1128),(1060,1138)],[(1168,745),(1262,745),(1520,1102),(1300,1142)],[(990,1255),(1255,1255),(1255,1385),(990,1385)]])
txt=boxes&(L>med+9)
txt=np.array(Image.fromarray(txt.astype('uint8')*255).filter(ImageFilter.MaxFilter(9)))>0
mask|=txt
mask|=poly_mask([[(318,845),(388,845),(400,960),(328,960)],[(1368,890),(1448,890),(1442,1012),(1362,1012)]])
mask=np.array(Image.fromarray(mask.astype('uint8')*255).filter(ImageFilter.MaxFilter(3)))>0
# diffusion fill of the base tone
out=a.copy();known=~mask
acc=np.where(known[...,None],out,0.);wt=known.astype(float)
cur=out.copy();cur[mask]=0
for it in range(400):
    s=np.zeros_like(cur);n=np.zeros((h,w))
    for dx,dy in((1,0),(-1,0),(0,1),(0,-1)):
        s+=np.roll(np.roll(cur*wt[...,None],dy,0),dx,1);n+=np.roll(np.roll(wt,dy,0),dx,1)
    upd=mask&(n>0);cur[upd]=s[upd]/n[upd][...,None];wt=np.where(mask,np.maximum(wt,(n>0)*.999),1.)
base=cur
# transplant engraving detail from a nearby clean spot
blur=lambda x,r:np.array(Image.fromarray(x.clip(0,255).astype('uint8')).filter(ImageFilter.GaussianBlur(r))).astype(float)
det=a-blur(a,4)
fill=np.zeros_like(a);got=np.zeros((h,w),bool)
for dx,dy in((28,0),(-28,0),(0,24),(0,-24),(48,12),(-48,-12),(70,0),(-70,0),(0,60),(0,-60),(110,0),(-110,0),(160,0),(-160,0),(0,110),(0,-110),(260,0),(-260,0)):
    sm=np.roll(np.roll(mask,dy,0),dx,1);sd=np.roll(np.roll(det,dy,0),dx,1)
    take=mask&~got&~sm;fill[take]=sd[take];got|=take
out[mask]=base[mask]+fill[mask]*.9
Lo=out.mean(-1);t=((Lo-np.percentile(Lo,.5))/(np.percentile(Lo,99.5)-np.percentile(Lo,.5))).clip(0,1)**.78
def gmap(stops):
    s=np.array([[int(c[i:i+2],16) for i in(1,3,5)] for c in stops],float);x=np.linspace(0,1,len(s))
    return np.stack([np.interp(t,x,s[:,k]) for k in range(3)],-1)
mus=gmap(['#4A2622','#7E4038','#B2675A','#D7998B','#F0CFC5','#FBEEE9'])
bone=gmap(['#5E4A3C','#94775E','#C9AA8A','#E6D2B7','#F5EBDA','#FCF8F0'])
muc=gmap(['#4E2628','#8A4B4A','#C27F78','#E5B0A6','#F6D8D0','#FCEFEB'])
fat=gmap(['#5A4524','#94783F','#D3B36A','#EFD9A0','#FAEFCF','#FDF8E8'])
def M(polys,r=22):
    im=Image.new('L',(w,h),0);d=ImageDraw.Draw(im)
    for p in polys: d.polygon([g(*q) for q in p],fill=255)
    return (np.array(im.filter(ImageFilter.GaussianBlur(r)))/255.)[...,None]
mb=M([[(0,350),(1800,350),(1800,560),(1500,470),(1300,470),(1180,560),(990,600),(800,600),(620,560),(500,470),(300,470),(0,560)]],30)
mf=M([[(0,350),(1800,350),(1800,420),(0,420)]],20)*0
mo=M([[(728,595),(1010,595),(1020,900),(1010,1185),(728,1185),(715,900)]],14)
col=mus*(1-mb)+bone*mb
col=col*(1-mo)+muc*mo
Image.fromarray(col.clip(0,255).astype('uint8')).resize((1000,600),Image.LANCZOS).save(H/'floor.webp',quality=84,method=6)
Image.fromarray(col.clip(0,255).astype('uint8')).save(H/'tmp/floor.png')
