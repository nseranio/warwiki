"""Female perineum crops for the tear-grade figure: deep view with both sphincter rings drawn in, and the same with skin put back."""
import numpy as np,math;from PIL import Image,ImageFilter,ImageDraw
a=Image.open('female-clean.png').convert('RGB');W,H=a.size
A=np.asarray(a).astype(float)
CX,CY=465.5,735.0
AN=(24,55);IA=(34,66);EA=(60,94)
Z=4
big=a.resize((W*Z,H*Z),Image.LANCZOS);d=ImageDraw.Draw(big,'RGBA')
def ell(r,fill,outline=None,w=1): d.ellipse([(CX-r[0])*Z,(CY-r[1])*Z,(CX+r[0])*Z,(CY+r[1])*Z],fill=fill,outline=outline,width=int(w*Z))
ell((EA[0]+3,EA[1]+3),(226,232,236,255))
ell(EA,(214,122,100,255),(120,58,48,255),1.2)
for i in range(1,9):
    t=i/9;r=(IA[0]+(EA[0]-IA[0])*t,IA[1]+(EA[1]-IA[1])*t);c=(236,156,134,255) if i%2 else (186,96,78,255)
    d.ellipse([(CX-r[0])*Z,(CY-r[1])*Z,(CX+r[0])*Z,(CY+r[1])*Z],outline=c,width=int(1.1*Z))
ell(IA,(243,218,206,255),(150,104,92,255),1)
for i in range(1,4):
    t=i/4;r=(AN[0]+(IA[0]-AN[0])*t,AN[1]+(IA[1]-AN[1])*t)
    d.ellipse([(CX-r[0])*Z,(CY-r[1])*Z,(CX+r[0])*Z,(CY+r[1])*Z],outline=(214,178,164,255),width=int(.8*Z))
deep=np.asarray(big.resize((W,H),Image.LANCZOS)).astype(float)
ys,xs=np.mgrid[0:H,0:W]
inner=np.clip(1.12-np.hypot((xs-CX)/AN[0],(ys-CY)/AN[1]),0,.12)/.12
# the art's own anus, with its small leader-line scar mirrored away
art=A.copy();art[:, :int(CX)]=A[:, [int(2*CX)-x for x in range(int(CX))]]
deep=deep*(1-inner[...,None])+art*inner[...,None]
# fourth ring edge: epithelium outline
r,g,b=A[...,0],A[...,1],A[...,2]
skin=((r>225)&(g>190)&(b>160)&(r-b<75)&(g-b>8))|(A.min(2)>240)
m=Image.fromarray((~skin*255).astype('uint8')).filter(ImageFilter.MedianFilter(9));ImageDraw.floodfill(m,(2,2),128)
win=np.asarray(m)!=128
dist=np.asarray(Image.fromarray((win*255).astype('uint8')).filter(ImageFilter.GaussianBlur(34))).astype(float)/255
edge=np.asarray(Image.fromarray((win*255).astype('uint8')).filter(ImageFilter.GaussianBlur(2.5))).astype(float)/255
alpha=edge*(1-.26*np.clip((dist-.5)/.5,0,1)**.8)
keep=Image.new('L',(W,H),0);k=ImageDraw.Draw(keep)
k.ellipse([CX-40,205,CX+40,545],fill=255);k.polygon([(CX-38,440),(CX+38,440),(CX+22,575),(CX,592),(CX-22,575)],fill=255)
k.ellipse([CX-AN[0]-2,CY-AN[1]-2,CX+AN[0]+2,CY+AN[1]+2],fill=255)
keep=np.asarray(keep.filter(ImageFilter.GaussianBlur(3))).astype(float)/255
alpha*=1-keep
ring=np.clip(1.25-np.hypot((xs-CX)/EA[0],(ys-CY)/EA[1]),0,.2)/.2;alpha*=1-.22*ring
col=np.array([250,221,200.])-np.clip(1-np.abs(xs-CX)/300,0,1)[...,None]*np.array([4,12,16.])
sk=deep*(1-alpha[...,None])+col*alpha[...,None]
def save(arr,box,name,z=2):
    im=Image.fromarray(arr.clip(0,255).astype('uint8')).crop(box);im=im.resize((im.width*z,im.height*z),Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.6,70,2));im.save(name,quality=84)
BOX=(375,520,556,768);save(sk,BOX,'fem-skin.webp',3);save(deep,BOX,'fem-deep.webp',3);save(deep,(265,470,665,840),'fem-anat.webp')
if __name__=='__main__': save(sk,BOX,'t1.png');save(deep,(265,470,665,840),'t2.png')
