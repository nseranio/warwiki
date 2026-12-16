from chartlib import *
import math
gauss=lambda v,c,w,a:a*math.exp(-((v-c)**2)/(2*w*w))
pabd=lambda v:16+v*0.004+1.4*math.sin(v/9)+gauss(v,120,6,17)
pdet=lambda v:2.8+v*0.005+gauss(v,384,26,20)
pves=lambda v:pabd(v)+pdet(v)
VEND=480;X0,X1=170,1130
ch=[('Pves','vesical pressure',pves,BLUE,128),('Pabd','abdominal pressure',pabd,GREY,292),('Pdet','detrusor pressure',pdet,RED,456)]
HH=140;b='';plots={}
for i,(n,full,fn,c,y) in enumerate(ch):
    P=Plot(X0,y,X1,y+HH,500,60); plots[n]=P
    b+=P.frame(range(0,501,100),(0,20,40,60),None,None,xlabels=i==2,bg='#FCFAF9')
    b+=P.curve(fn,0,VEND,2,c,2.8)+P.axes()
    b+=T(X0-64,y+HH/2-2,n,19,700,c,'end')+T(X0-64,y+HH/2+17,'cm H₂O',13.5,400,SUB,'end')
P=plots['Pdet']; b+=T((X0+X1)/2,P.y1+56,'Infused volume (mL)',16.5,600,TEXT,'middle')
top=ch[0][4];bot=ch[2][4]+HH
for v,l in ((150,'FSF'),(250,'FDV'),(350,'SDV'),(VEND,'Capacity')):
    x=P.X(v); b+=f'<path d="M{f(x)},{top-8}V{bot}" stroke="#8C827E" stroke-width="1.1" stroke-dasharray="3 5"/>'+T(f(x),top-16,l,15.5,650,SUB,'middle')
# cough: Pves and Pabd rise together, Pdet does not
xc=P.X(120)
b+=f'<rect x="{f(xc-17)}" y="{top-2}" width="34" height="{bot-top+2}" fill="{BLUE}" opacity=".07"/>'
b+=halo(f(xc+15),top-16,'Cough',15.5,650,TEXT,'end')
Pv,Pd=plots['Pves'],plots['Pdet']
def note(x,y,lines,c=TEXT,bold=True):
    o=''
    for j,l in enumerate(lines): o+=halo(x,f(y+j*20),l,15.5 if j else 16.5,(650 if bold else 400) if j==0 else 400,c if j==0 else SUB)
    return o
def lead(x0,y0,x1,y1,c=TEXT): return f'<path d="M{x0},{y0}L{f(x1)},{f(y1)}" stroke="#fff" stroke-width="3.6"/><path d="M{x0},{y0}L{f(x1)},{f(y1)}" stroke="{c}" stroke-width="1.15"/><circle cx="{f(x1)}" cy="{f(y1)}" r="2.8" fill="{c}" stroke="#fff" stroke-width="1"/>'
xr=X1+82
b+=''
# right-hand notes
b+=f'<path d="M{xc+17},{Pd.Y(22)} H{xc+60}" stroke="{TEXT}" stroke-width="1.15"/>'
b+=note(f(xc+66),Pd.Y(22)+5,['No matching rise in Pdet'],TEXT,False)
b+=note(f(xc+30),Pv.Y(52),['Pves and Pabd rise together'],TEXT,False)
xd=P.X(384)
b+=lead(f(xd),f(Pd.Y(37)),xd,Pd.Y(pdet(384))-4,RED)
b+=halo(f(xd),f(Pd.Y(58)+4),'Detrusor overactivity',16.5,650,RED,'middle')+halo(f(xd),f(Pd.Y(58)+23),'involuntary phasic Pdet rise,',15,400,SUB,'middle')+halo(f(xd),f(Pd.Y(58)+41),'with or without urgency',15,400,SUB,'middle')
yk=bot+92
b+=f'<path d="M40,{yk}H1160" stroke="{RULE}"/>'
b+=T(40,yk+32,'Pdet = Pves − Pabd.  FSF first sensation of filling, FDV first desire to void, SDV strong desire to void.',15.5,400,SUB)
b+=T(40,yk+54,'All traces and milestone volumes are invented teaching examples, not patient data or reference thresholds.',15.5,400,SUB)
write('cystometrogram',page(yk+78,'Filling cystometrogram: three pressure channels','Detrusor pressure is vesical pressure minus abdominal pressure.',b))
