import re,pathlib
H=pathlib.Path(__file__).parent
raw=(H/'female-base.svg').read_text()
raw=re.sub(r'\s(?:inkscape|sodipodi):[\w-]+="[^"]*"','',raw).replace('xlink:href','href')
raw=re.sub(r'<!--.*?-->','',raw,flags=re.S)
INNER=re.search(r'<svg[^>]*>(.*)</svg>',raw,re.S).group(1)
# drop the gland outlines: mask the small glands out of the line layer, then close the gap in the vestibule line
def el(i): return re.search(r'<(path|image|rect)\b[^>]*data-i="%d"[^>]*?(/>|></\1>)'%i,INNER).group(0)
MASK='<mask id="gl" maskUnits="userSpaceOnUse" x="0" y="0" width="800" height="550"><rect width="800" height="550" fill="#fff"/><path d="M291,341 L299,329 L306,331 L300,345 L293,349 L287.6,352.4 L284.4,353.6 L285,350Z M334.5,359 L345,352 L350,343 L366,343 L366,358 L349,359 L338,360.5Z" fill="#000"/></mask>'
e=el(53);INNER=INNER.replace(e,MASK+'<g mask="url(#gl)">'+e+'</g>')
DEFS='''
<filter id="warm" color-interpolation-filters="sRGB"><feColorMatrix values=".51 0 0 0 .49  0 2.0 0 0 -1  0 0 2.4 0 -1.4  0 0 0 1 0"/></filter>
<filter id="warmskin" color-interpolation-filters="sRGB"><feColorMatrix values=".42 0 0 0 .58  0 .85 0 0 .15  0 0 1.05 0 -.05  0 0 0 1 0"/></filter>
<filter id="wall" color-interpolation-filters="sRGB"><feColorMatrix values="1.08 0 0 0 -.08  0 2.8 0 0 -1.8  0 0 3.2 0 -2.2  0 0 0 1 0"/></filter>
<filter id="bone" color-interpolation-filters="sRGB"><feColorMatrix values=".96 0 0 0 0  0 .92 0 0 0  0 0 .9 0 0  0 0 0 1 0"/></filter>
<filter id="bowel" color-interpolation-filters="sRGB"><feColorMatrix values=".9 0 0 0 .1  0 1 0 0 0  0 0 1 0 0  0 0 0 1 0"/></filter>
<filter id="lum" color-interpolation-filters="sRGB"><feColorMatrix values="1 0 0 0 0  0 1 0 0 0  0 0 1 0 0  0 0 0 1 0"/></filter>
'''
def wrap(body,vb,w=1600):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}"><defs>{DEFS}</defs><rect x="-500" y="-500" width="3000" height="3000" fill="#fff"/>{body}</svg>'
if __name__=='__main__':
    grid=''.join(f'<path d="M{x},0V550" stroke="#00f" stroke-width=".15"/><text x="{x}" y="{y}" font-size="4">{x},{y}</text>' for x in range(200,460,20) for y in range(140,400,20))+''.join(f'<path d="M0,{y}H800" stroke="#00f" stroke-width=".15"/>' for y in range(140,400,20))
    (H/'tmp/f.svg').write_text(wrap(INNER,'0 0 800 550')); (H/'tmp/fz.svg').write_text(wrap(INNER+grid,'200 150 260 220'))
