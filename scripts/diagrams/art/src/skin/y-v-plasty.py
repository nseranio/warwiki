from skinlib import *
f=lambda n:f'{n:.1f}'
cx=BW/2;y0=62;AD=112;ST=78;HW=78
AL,AR,J,S=(cx-HW,y0),(cx+HW,y0),(cx,y0+AD),(cx,y0+AD+ST)
mk=f'stroke="{BLUE}" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round" fill="none"'
axis=f'<path d="M{cx},24V{BH-22}" stroke="{SUB}" stroke-width="1" stroke-dasharray="3 5" opacity=".75"/>'
TINT=f'fill="{BLUE}" opacity=".11"'
# 1 design
s,e=block(1)
g=axis+f'<path d="{pth([AL,J,AR])}" {TINT}/><path d="M{f(AL[0])},{AL[1]}L{cx},{J[1]}L{f(AR[0])},{AR[1]}M{cx},{J[1]}V{S[1]}" {mk}/>'
g+=T(cx,y0+44,'flap',17,600,BLUE,'middle')
p1=s+g+e+lab(250,J[1]+ST*.5+40,cx+2,J[1]+ST*.55,['stem'])
# 2 advancing
k=.55; s,e=block(2)
jx=HW*ST/(AD+ST)  # where the old junction lands on the final V side
JL,JR=(cx-jx-5,J[1]),(cx+jx+5,J[1]); Tp=(cx,J[1]+ST*.4)
w=pth([AL,JL,S,JR,AR])
g=f'<clipPath id="yw"><path d="{w}"/></clipPath><g clip-path="url(#yw)"><use href="#tfat" x="-6" y="-20"/><path d="{w}" fill="#A9321F" opacity=".25"/><path d="{w}" fill="none" stroke="#4A1A10" stroke-width="12" opacity=".4" filter="url(#b5)"/>'
g+=f'<path d="M{f(AR[0])},{AR[1]}L{f(JR[0])},{JR[1]}L{cx},{S[1]}l0,12L{f(JR[0])},{JR[1]+12}L{f(AR[0])},{AR[1]+12}Z" fill="url(#derm)"/><path d="M{f(AR[0])},{AR[1]+2}L{f(JR[0])},{JR[1]+2}L{cx},{S[1]+2}" fill="none" stroke="#F9E2D2" stroke-width="3.2"/>' if 0 else ''
g+='</g>'
fl=f'M{f(AL[0])},{AL[1]} L{f(Tp[0]-5)},{f(Tp[1]-7)} Q{Tp[0]},{Tp[1]+1} {f(Tp[0]+5)},{f(Tp[1]-7)} L{f(AR[0])},{AR[1]}Z'
g+=f'<path d="{fl}" fill="#3A160D" opacity=".45" filter="url(#b2)" transform="translate(1.5 5)" clip-path="url(#yw)"/>'
g+=f'<clipPath id="yf"><path d="{fl}"/></clipPath><g clip-path="url(#yf)"><use href="#tskin" x="-8" y="-8"/><path d="{fl}" {TINT}/><path d="{fl}" fill="none" stroke="#EBAE9C" stroke-width="9"/><path d="{fl}" fill="none" stroke="#F9E2D2" stroke-width="3.6"/></g>'
g+=f'<path d="M{f(AL[0])},{AL[1]} L{f(Tp[0]-5)},{f(Tp[1]-7)} Q{Tp[0]},{Tp[1]+1} {f(Tp[0]+5)},{f(Tp[1]-7)} L{f(AR[0])},{AR[1]}" fill="none" stroke="{INK}" stroke-width="1.2" stroke-linejoin="round"/>'
g+=f'<path d="{pth([AL,JL,S,JR,AR],False)}" fill="none" stroke="{INK}" stroke-width="1.2" stroke-linejoin="round"/>'
g+=arrow(f'M{cx},{y0+34} V{Tp[1]-34}',4.4)
p2=s+g+e
# 3 closed
s,e=block(3)
g=axis+f'<path d="{pth([AL,S,AR])}" {TINT}/>'+seam([AL,S,AR])+stitches(AL,S,7,1)+stitches(S,AR,7,1)
g+=T(cx,y0+44,'flap',17,600,BLUE,'middle')
p3=s+g+e
X=[60,440,820];Y=152;body=''
for x,p,t in zip(X,(p1,p2,p3),('1. Y incision','2. Flap advanced along the stem','3. V closure')):
    body+=T(x,Y-16,t,18.5,650)+f'<g transform="translate({x} {Y})">{p}</g>'
x=1156;ya,yb=Y+J[1],Y+S[1]
body+=f'<path d="M{820+cx+8},{ya}H{x+7}M{820+cx+8},{yb}H{x+7}" stroke="{BLUE}" stroke-width="1" stroke-dasharray="4 4" opacity=".85"/><path d="M{x},{ya}V{yb}M{x-6},{ya}h12M{x-6},{yb}h12" stroke="{BLUE}" stroke-width="2" fill="none"/><text transform="translate({x+20} {(ya+yb)/2}) rotate(-90)" text-anchor="middle" font-size="15.5" font-weight="600" fill="{BLUE}" {F}>advancement</text>'
yk=Y+BH+62+34
cap=[['The flap lies between the two arms.','The stem continues from their junction.'],['The flap slides along the stem.','It is not lifted off its base.'],['The flap tip sits at the end of the stem.','The closure forms a V.']]
for x,c in zip(X,cap):
    for j,l in enumerate(c): body+=T(x,yk+j*21,l,15.5,400,'#443B39')
body+=f'<path d="M40,{yk+52}H1160" stroke="{RULE}"/>'+T(40,yk+84,'The drawing shows how local tissue is redistributed. It does not give a length gain.',15.5,400,SUB)
write('y-v-plasty',page(yk+108,'Y-V plasty: advancement flap','A triangular flap advances along the stem of a Y incision, and the wound closes as a V.',body,tex_defs()))
