import numpy as np;from PIL import Image
from edgefill import *
A='../../../WARWIKI/figures-real-art/static/img/anatomy/'
def load(n):
    a=Image.open(A+n).convert('RGBA');b=Image.new('RGBA',a.size,'white');b.alpha_composite(a);return np.asarray(b.convert('RGB')).astype(float)
def run(im,segs):
    o=im.copy()
    for s in segs: im=fixline(im,s)
    m=linemask(o)[...,None]; return o*(1-m)+im*m
M=[((374,141),(443,62)),((303,389),(711,215)),((446,388),(711,215)),((711,215),(812,215)),((337,497),(679,352)),((391,500),(679,352)),((679,352),(780,352)),((295,580),(664,659)),((431,582),(664,659)),((664,659),(797,659)),((384,674),(921,792)),((387,727),(773,895)),((301,768),(791,981)),((422,778),(791,981)),((374,838),(891,1067)),((220,824),(717,1150)),((457,893),(717,1150))]
m=run(load('openstax-male-perineum.png'),M)[:, :760]
# symmetric outer skin: mirror the label-free left side about x=371
H,W,_=m.shape
mir=m[:, ::-1]; sh=W-1-2*371.5   # column x maps to 743-x
xs=np.arange(W); src=np.clip(743-xs,0,W-1); mir=m[:,src]
w=np.clip((xs-672)/10,0,1)[None,:,None]; m=m*(1-w)+mir*w
Image.fromarray(m.clip(0,255).astype('uint8')).save('male-clean.png')
F=[((864,62),(863,208)),((437,115),(990,267)),((437,115),(755,257)),((355,115),(437,115)),((491,252),(959,346)),((491,252),(788,349)),((390,252),(491,252)),((372,378),(864,378)),((364,483),(864,483)),((464,559),(1007,600)),((464,559),(751,612)),((372,559),(464,559)),((250,691),(850,721)),((396,795),(831,748)),((384,881),(786,814)),((384,881),(979,826)),((286,881),(384,881)),((256,967),(865,926)),((452,1050),(783,945)),((452,1050),(1097,888)),((352,1050),(452,1050))]
f=run(load('openstax-female-perineum.png'),F)
Image.fromarray(f.clip(0,255).astype('uint8')).save('female-clean.png')
# finish: the art is symmetrical, so take the cleaner side where two leader lines met
def mirror(im,axis2,keep_left,seam,bw=10,y0=0):
    """replace the far side with the mirror of the clean side beyond `seam`; axis2 = x+x'"""
    H,W,_=im.shape;xs=np.arange(W);ok=(axis2-xs>=0)&(axis2-xs<W);mir=im[:,np.clip(axis2-xs,0,W-1)];
    w=np.clip((xs-seam)/bw,0,1) if keep_left else np.clip((seam-xs)/bw,0,1)
    w=np.repeat((w*ok)[None,:],H,0);w[:y0]=0
    return im*(1-w[...,None])+mir*w[...,None]
def axis(im,c,y0,y1,half):
    best=min(range(2*c-24,2*c+25),key=lambda a:np.abs(im[y0:y1,[a-x for x in range(c-half,c-60)]]-im[y0:y1,range(c-half,c-60)]).mean());return best
a=axis(m,371,350,950,290);b=axis(f,863,120,990,380);print('axes',a,b)
m=mirror(m,a,True,432,12,121)
m[:120,430:]=255
Image.fromarray(m.clip(0,255).astype('uint8')).save('male-clean.png')
f=mirror(f,b,False,796,12,0)[:,398:]
f[:60,:]=255
Image.fromarray(f.clip(0,255).astype('uint8')).save('female-clean.png')
