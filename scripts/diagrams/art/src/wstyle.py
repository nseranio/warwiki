"""Shared look for WARWIKI figures (matches aast-renal and aus-components)."""
import base64,pathlib
INK='#3B2F2E';TEXT='#26201F';SUB='#554B49';BLUE='#185FA5';RULE='#D8D0CC'
F="font-family=\"Inter,'Helvetica Neue',Helvetica,Arial,sans-serif\""
def T(x,y,s,size=17,w=400,c=TEXT,a='start'):
    return f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{w}" fill="{c}" text-anchor="{a}" {F}>{s}</text>'
def lab(tx,ty,px,py,lines,sub=(),a='start',blue=False):
    """Label at (tx,ty) with a leader to (px,py). a='start': text right of art; 'end': text left of art."""
    ex=tx+(-10 if a=='start' else 10);c=BLUE if blue else TEXT
    s=f'<path d="M{ex},{ty-6} L{px},{py}" stroke="#fff" stroke-width="3.6"/><path d="M{ex},{ty-6} L{px},{py}" stroke="{TEXT}" stroke-width="1.15"/><circle cx="{px}" cy="{py}" r="2.8" fill="{TEXT}" stroke="#fff" stroke-width="1"/>'
    for i,l in enumerate(lines): s+=T(tx,ty+i*22,l,17.5,650 if blue else 450,c,a)
    for i,l in enumerate(sub): s+=T(tx,ty+len(lines)*22+i*19-1,l,15,400,SUB,a)
    return s
def embed(path,x,y,w,h,extra=''):
    p=pathlib.Path(path);m={'webp':'webp','png':'png','jpg':'jpeg'}[p.suffix[1:]]
    return f'<image x="{x}" y="{y}" width="{w}" height="{h}" href="data:image/{m};base64,{base64.b64encode(p.read_bytes()).decode()}" {extra}/>'
DEFS='''
<filter id="sh" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur in="SourceAlpha" stdDeviation="1.6"/><feOffset dx="1" dy="1.8"/><feComponentTransfer><feFuncA type="linear" slope=".28"/></feComponentTransfer><feMerge><feMergeNode/><feMergeNode in="SourceGraphic"/></feMerge></filter>
<radialGradient id="dev" cx=".38" cy=".32" r=".75"><stop offset="0" stop-color="#EAF5FB"/><stop offset=".45" stop-color="#B9DAEC"/><stop offset="1" stop-color="#6FA5C6"/></radialGradient>
<linearGradient id="metal" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#AEB9C0"/><stop offset=".35" stop-color="#F7F9FA"/><stop offset="1" stop-color="#A3AEB6"/></linearGradient>
<linearGradient id="mucosa" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#EFC3B8"/><stop offset="1" stop-color="#D08F84"/></linearGradient>
<linearGradient id="muscle" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#D98A78"/><stop offset="1" stop-color="#B45F50"/></linearGradient>
<linearGradient id="skin" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FBE3D3"/><stop offset="1" stop-color="#F0C9B0"/></linearGradient>
<linearGradient id="fat" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FBE7B0"/><stop offset="1" stop-color="#EBC676"/></linearGradient>'''
def page(h,title,subtitle,body,defs=''):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 {h}" role="img"><defs>{DEFS}{defs}</defs><rect width="1200" height="{h}" fill="#fff"/>{T(40,50,title,27,700)}{T(40,80,subtitle,16.5,400,SUB)}{body}</svg>'
