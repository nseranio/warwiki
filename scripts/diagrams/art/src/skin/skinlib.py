import sys,pathlib,math,base64
H=pathlib.Path(__file__).parent; sys.path.insert(0,str(H.parent))
from wstyle import *
TH=H/'tmp'
def b64(n): return 'data:image/webp;base64,'+base64.b64encode((TH/n).read_bytes()).decode()
BW,BH=320,320
def tex_defs(skinw=340,skinh=380,fatw=340,fath=380):
    """One copy of each texture, reused through <use>."""
    return f'''<image id="tskin" width="{skinw}" height="{skinh}" preserveAspectRatio="none" href="{b64('skin.webp')}"/><image id="tfat" width="{fatw}" height="{fath}" preserveAspectRatio="none" href="{b64('fat.webp')}"/>
<linearGradient id="derm" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#EDAE9C"/><stop offset="1" stop-color="#D98F7D"/></linearGradient>
<linearGradient id="vig" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".28"/><stop offset=".5" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#A8664C" stop-opacity=".22"/></linearGradient>
<filter id="b2" x="-40%" y="-40%" width="180%" height="180%"><feGaussianBlur stdDeviation="2"/></filter><filter id="b5" x="-40%" y="-40%" width="180%" height="180%"><feGaussianBlur stdDeviation="5"/></filter><filter id="b9" x="-40%" y="-40%" width="180%" height="180%"><feGaussianBlur stdDeviation="9"/></filter>
<marker id="ah" viewBox="0 0 10 10" refX="6" refY="5" markerWidth="4.6" markerHeight="4.6" orient="auto-start-reverse"><path d="M0,0L10,5L0,10L2.6,5Z" fill="{BLUE}"/></marker>'''
def wavy(x0,y0,x1,y1,amp,n,ph):
    pts=[]
    for i in range(n+1):
        t=i/n; w=amp*(math.sin(t*9+ph)+.5*math.sin(t*21+ph*2))*math.sin(math.pi*t)
        L=math.hypot(x1-x0,y1-y0); nx,ny=-(y1-y0)/L,(x1-x0)/L
        pts.append((x0+(x1-x0)*t+nx*w,y0+(y1-y0)*t+ny*w))
    return pts
def pth(p,close=True): return 'M'+' L'.join(f'{x:.1f},{y:.1f}' for x,y in p)+('Z' if close else '')
def block(i,w=BW,h=BH,face=62):
    """A slab of skin seen from above with its front edge cut to show dermis and fat."""
    W=w;r=10
    top=f'M{r},0 H{W-r} Q{W},0 {W},{r} V{h} H0 V{r} Q0,0 {r},0Z'
    e=wavy(0,h+6,W,h+6,1.2,40,i); d=wavy(0,h+25,W,h+25,2.6,44,i+2); f=wavy(0,h+face,W,h+face,3.4,44,i+4)
    low=f'M0,{h} H{W} L{W},{h+face} '+' '.join(f'L{x:.1f},{y:.1f}' for x,y in reversed(f))+'Z'
    s=f'<clipPath id="ct{i}"><path d="{top}"/></clipPath><clipPath id="cf{i}"><path d="{low}"/></clipPath>'
    s+=f'<path d="{low}" fill="#7A4A38" opacity=".28" transform="translate(3 7)" filter="url(#b5)"/>'
    s+=f'<g clip-path="url(#cf{i})"><use href="#tfat" x="0" y="{h+4}"/>'
    s+=f'<path d="{pth(d,False)} L{W},{h} L0,{h}Z" fill="url(#derm)"/><path d="{pth(e,False)} L{W},{h} L0,{h}Z" fill="#F7DCC9"/><path d="{pth(e,False)}" fill="none" stroke="#C98570" stroke-width=".9"/><path d="{pth(d,False)}" fill="none" stroke="#A9644E" stroke-width="1"/>'
    import random; R=random.Random(i)
    for k in range(34):
        x=R.uniform(4,W-20);y=h+R.uniform(9,21);s+=f'<path d="M{x:.1f},{y:.1f}q6,{R.uniform(-2.5,2.5):.1f} {R.uniform(11,19):.1f},0" fill="none" stroke="{R.choice(["#F6C9BA","#C67C6A"])}" stroke-width=".7" opacity=".75"/>'
    for k in range(7): # plexus vessels cut on the face
        x=22+k*46+R.uniform(-8,8); c='#B4373B' if k%2 else '#4B6FA5'
        s+=f'<circle cx="{x:.1f}" cy="{h+27+R.uniform(0,3):.1f}" r="2.6" fill="{c}" stroke="{INK}" stroke-width=".7"/>'
    s+='</g>'
    s+=f'<path d="{low}" fill="none" stroke="{INK}" stroke-width="1.3" stroke-linejoin="round"/>'
    s+=f'<g clip-path="url(#ct{i})"><use href="#tskin" x="-8" y="-8"/><rect width="{W}" height="{h}" fill="url(#vig)"/>'
    end=f'</g><path d="{top}" fill="none" stroke="{INK}" stroke-width="1.4"/>'
    return s,end
def stitches(p,q,n,flip=1,c='#22415F',size=7.5):
    """Simple interrupted sutures across the line p-q, with a knot on one side."""
    (x0,y0),(x1,y1)=p,q; L=math.hypot(x1-x0,y1-y0); ux,uy=(x1-x0)/L,(y1-y0)/L; nx,ny=-uy*flip,ux*flip; s=''
    for k in range(n):
        t=(k+.5)/n; x,y=x0+(x1-x0)*t,y0+(y1-y0)*t
        ax,ay,bx,by=x-nx*size,y-ny*size,x+nx*size,y+ny*size
        s+=f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{size+1}" ry="3.4" transform="rotate({math.degrees(math.atan2(ny,nx)):.0f} {x:.1f} {y:.1f})" fill="#B55B4C" opacity=".22"/>'
        s+=f'<path d="M{ax:.1f},{ay:.1f}L{bx:.1f},{by:.1f}" stroke="#7B3F34" stroke-width="2.6" opacity=".25" transform="translate(.8 1.2)"/><path d="M{ax:.1f},{ay:.1f}L{bx:.1f},{by:.1f}" stroke="{c}" stroke-width="1.9" stroke-linecap="round"/>'
        kx,ky=bx,by
        s+=f'<path d="M{kx:.1f},{ky:.1f}q{(nx*3+ux*4):.1f},{(ny*3+uy*4):.1f} {(nx*3+ux*8):.1f},{(ny*3+uy*8):.1f}M{kx:.1f},{ky:.1f}q{(nx*4-ux*2):.1f},{(ny*4-uy*2):.1f} {(nx*8-ux*3):.1f},{(ny*8-uy*3):.1f}" fill="none" stroke="{c}" stroke-width="1.2" stroke-linecap="round"/><circle cx="{kx:.1f}" cy="{ky:.1f}" r="2.3" fill="{c}"/>'
    return s
def seam(pts):
    d=pth(pts,False)
    return f'<path d="{d}" fill="none" stroke="#C4614F" stroke-width="9" opacity=".28" filter="url(#b2)" stroke-linejoin="round"/><path d="{d}" fill="none" stroke="#8E3B32" stroke-width="1.9" stroke-linejoin="round" stroke-linecap="round"/><path d="{d}" fill="none" stroke="#FBE5D8" stroke-width="1" opacity=".7" transform="translate(-1.2 -1.6)" stroke-linejoin="round"/>'
def arrow(d,w=4): return f'<path d="{d}" fill="none" stroke="#fff" stroke-width="{w+4}" stroke-linecap="round" opacity=".9"/><path d="{d}" fill="none" stroke="{BLUE}" stroke-width="{w}" stroke-linecap="butt" marker-end="url(#ah)"/>'
def write(name,svg):
    p=H/f'{name}.svg'; p.write_text(svg); print(name,p.stat().st_size//1024,'KB')
