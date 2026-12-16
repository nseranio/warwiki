from chartlib import *
LO,UP,K=20,40,2   # BOOI boundaries and flow coefficient, as in scripts/diagrams/lib/quantitative.js
bound=lambda q,i:K*q+i
booi=lambda q,p:p-K*q
cls=lambda q,p:'Obstructed' if booi(q,p)>UP else 'Unobstructed' if booi(q,p)<LO else 'Equivocal'
P=Plot(130,130,930,600,30,120)
pt=lambda q,p:f'{P.X(q):.1f},{P.Y(p):.1f}'
Z={'Obstructed':('#F4D9D4','#8E2B22'),'Equivocal':('#F6E7C4','#7A5410'),'Unobstructed':('#DCEADB','#2E6238')}
b=P.frame(range(0,31,5),range(0,121,20),'Qmax (mL/s)','Pdet at Qmax (cm H₂O)')
b+=f'<polygon points="{pt(0,0)} {pt(30,0)} {pt(30,bound(30,LO))} {pt(0,bound(0,LO))}" fill="{Z["Unobstructed"][0]}"/>'
b+=f'<polygon points="{pt(0,bound(0,LO))} {pt(30,bound(30,LO))} {pt(30,bound(30,UP))} {pt(0,bound(0,UP))}" fill="{Z["Equivocal"][0]}"/>'
b+=f'<polygon points="{pt(0,bound(0,UP))} {pt(30,bound(30,UP))} {pt(30,120)} {pt(0,120)}" fill="{Z["Obstructed"][0]}"/>'
for v in range(20,121,20): b+=f'<path d="M{P.x0},{f(P.Y(v))}H{P.x1}" stroke="#fff" stroke-width="1" opacity=".7"/>'
for v in range(5,31,5): b+=f'<path d="M{f(P.X(v))},{P.y0}V{P.y1}" stroke="#fff" stroke-width="1" opacity=".7"/>'
for i,c in ((UP,Z['Obstructed'][1]),(LO,Z['Unobstructed'][1])):
    b+=f'<path d="M{pt(0,bound(0,i))} L{pt(30,bound(30,i))}" stroke="{c}" stroke-width="2.4"/>'
import math
ang=-math.degrees(math.atan2((P.Y(0)-P.Y(K*10)),(P.X(10)-P.X(0))))
def along(q,i,s,c,dy): 
    x,y=P.X(q),P.Y(bound(q,i)); return f'<text transform="translate({x:.1f} {y:.1f}) rotate({ang:.1f})" x="0" y="{dy}" font-size="15.5" font-weight="600" fill="{c}" text-anchor="middle" {F}>{s}</text>'
b+=along(21,UP,'BOOI = 40',Z['Obstructed'][1],-9)+along(21,LO,'BOOI = 20',Z['Unobstructed'][1],21)
b+=T(f(P.X(2.2)),f(P.Y(104)),'Obstructed',22,700,Z['Obstructed'][1])+T(f(P.X(2.2)),f(P.Y(104)+22),'BOOI above 40',15.5,400,Z['Obstructed'][1])
b+=along(8.2,30,'Equivocal',Z['Equivocal'][1],-1).replace('font-size="15.5" font-weight="600"','font-size="22" font-weight="700"')+along(8.2,30,'BOOI 20 to 40',Z['Equivocal'][1],19).replace('font-weight="600"','font-weight="400"')
b+=T(f(P.X(17.5)),f(P.Y(18)),'Unobstructed',22,700,Z['Unobstructed'][1])+T(f(P.X(17.5)),f(P.Y(18)+22),'BOOI below 20',15.5,400,Z['Unobstructed'][1])
b+=P.axes()
ex=[(7,88),(12,52),(23,30)]
for q,p in ex:
    c=Z[cls(q,p)][1]; b+=dot(P.X(q),P.Y(p),c,7)
# worked examples beside the plot
x=972;y=150
b+=T(x,y,'Worked examples',17,650)
for k,(q,p) in enumerate(ex):
    c=Z[cls(q,p)][1]; yy=y+38+k*96
    b+=dot(x+8,yy-5,c,7)+T(x+26,yy,f'Qmax {q}, Pdet {p}',16,600)+T(x+26,yy+22,f'{p} − 2 × {q} = {str(booi(q,p)).replace("-","−")}',15.5,400,SUB)+T(x+26,yy+44,cls(q,p),15.5,600,c)
b+=f'<path d="M{x},{y+320}H1160" stroke="{RULE}"/>'
for j,l in enumerate(['Male classification only.','Not a female BOO nomogram.','Dots are hypothetical','examples.']): b+=T(x,y+350+j*21,l,15,400,SUB)
b+=f'<path d="M40,690H1160" stroke="{RULE}"/>'+T(40,722,'Values of exactly 20 and 40 are equivocal. Low pressure with low flow does not by itself establish detrusor underactivity.',15.5,400,SUB)
write('pressure-flow-nomogram',page(746,'Male pressure-flow nomogram (ICS)','BOOI = Pdet at Qmax − 2 × Qmax. Above 40 is obstructed, 20 to 40 is equivocal and below 20 is unobstructed.',b))
