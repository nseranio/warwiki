import sys,pathlib,math
H=pathlib.Path(__file__).parent;sys.path[:0]=[str(H),str(H.parent)]
from wstyle import *
import fbase
S=2.4;OX,OY=150-195*S,104-130*S
P=lambda x,y:(round(OX+x*S,1),round(OY+y*S,1))
HOT='#B3403A'
def spline(pts,wave=0,n=14):
    q=[pts[0]]+pts+[pts[-1]];o=[]
    for i in range(1,len(q)-2):
        for k in range(n):
            t=k/n;a,b,c,d=q[i-1:i+3]
            o.append(tuple(.5*((2*b[j])+(-a[j]+c[j])*t+(2*a[j]-5*b[j]+4*c[j]-d[j])*t*t+(-a[j]+3*b[j]-3*c[j]+d[j])*t**3) for j in(0,1)))
    o.append(pts[-1])
    if wave:
        L=0;r=[o[0]]
        for i in range(1,len(o)-1):
            dx,dy=o[i+1][0]-o[i-1][0],o[i+1][1]-o[i-1][1];m=math.hypot(dx,dy) or 1;L+=math.hypot(o[i][0]-o[i-1][0],o[i][1]-o[i-1][1])
            w=wave*(.7*math.sin(L/2.1)+.5*math.sin(L/3.7+1));r.append((o[i][0]-dy/m*w,o[i][1]+dx/m*w))
        o=r+[o[-1]]
    return o
dd=lambda p:'L'.join(f'{x:.2f},{y:.2f}' for x,y in p)
ant=spline([(318.5,357),(331,330),(347.5,302),(378,265),(389.5,245),(391.5,227)],.55)
post=spline([(329.5,359.5),(341.5,340),(350,316),(366,288),(394,242),(409.5,213),(417.5,190),(416,185)],.55)
cerv='L414.6,188 C416,200 412,210 407,210.5 L403.5,210 C405.5,217 404.5,223 401.5,225.6 C397,227.4 393,226.4 391.5,226'
vag=f'''<path d="M{dd(ant[::-1])} L{dd(post)} {cerv}Z" fill="#B9625B"/>
<path d="M{dd(ant[::-1])} L{dd(post)} {cerv}Z" fill="url(#lumv)" stroke="#4A3A38" stroke-width="1"/>'''
art=f'<g mask="url(#fade)"><g transform="translate({OX} {OY}) scale({S})">{fbase.INNER}{vag}</g></g>'
defs=fbase.DEFS+f'''<linearGradient id="lumv" gradientUnits="userSpaceOnUse" x1="352" y1="290" x2="366" y2="297"><stop offset="0" stop-color="#F3CCC1"/><stop offset=".5" stop-color="#FBE6DE"/><stop offset="1" stop-color="#F0C1B5"/></linearGradient>
<filter id="bl" x="-10%" y="-10%" width="120%" height="120%"><feGaussianBlur stdDeviation="16"/></filter><mask id="fade" maskUnits="userSpaceOnUse" x="0" y="0" width="1200" height="900"><rect x="178" y="128" width="556" height="588" rx="70" fill="#fff" filter="url(#bl)"/></mask>'''
def halo(x,y,s,size=19,w=700,c=BLUE,a='start'):
    return T(x,y,s,size,w,c,a).replace('<text','<text paint-order="stroke" stroke="#fff" stroke-width="5" stroke-linejoin="round"',1)
g=''
hy=P(0,358.2)[1]
# reference plane and ruler
RX=850;CM=50;yat=lambda v:hy+v*CM
for a,b,f,n,sub,c in((-3.7,-1,'#E3EEE0','Stage 0 to I*','more than 1 cm above','#3F6B3A'),(-1,1,'#FBF0D2','Stage II','within 1 cm of the hymen','#8A5A12'),(1,2.7,'#F7DFDA','Stage III to IV*','more than 1 cm below','#98332D')):
    g+=f'<rect x="{RX}" y="{yat(a):.1f}" width="290" height="{(b-a)*CM:.1f}" fill="{f}"/>'+T(RX+52,(yat(a)+yat(b))/2-3,n,17.5,650,c)+T(RX+52,(yat(a)+yat(b))/2+18,sub,15,400,SUB)
g+=f'<path d="M{RX},{yat(-3.7):.1f}V{yat(2.7):.1f}" stroke="{TEXT}" stroke-width="1.4"/>'
for v in range(-3,3):
    g+=f'<path d="M{RX-5},{yat(v):.1f}h10" stroke="{TEXT}" stroke-width="1.3"/>'+(T(RX+14,yat(v)+5,('+%d'%v if v>0 else '&#8722;%d'%-v if v else '0'),15,650 if v==0 else 450,HOT if v==0 else TEXT) )
g+=T(RX-2,yat(-3.7)-10,'cm from the hymen',15,400,SUB)
g+=f'<path d="M172,{hy}H{RX-6}" stroke="#fff" stroke-width="4"/><path d="M172,{hy}H{RX-6}" stroke="{HOT}" stroke-width="1.8" stroke-dasharray="8 5"/>'
g+=halo(RX-14,hy-9,'Hymen = 0',17.5,650,HOT,'end')
# tvl down the canal
mid=spline([(324.4,357),(336.5,334),(349.5,308),(372,277),(392,243),(402,231)])
mid2=spline([(402,231),(411,212),(416,192)])
m=[P(*p) for p in mid+mid2[1:]]
def arrow(p,q):
    a=math.degrees(math.atan2(q[1]-p[1],q[0]-p[0]));return f'<path transform="translate({q[0]} {q[1]}) rotate({a:.0f})" d="M0,0L-9,-4L-9,4Z" fill="{TEXT}"/>'
g+=f'<path d="M{dd(m)}" fill="none" stroke="{TEXT}" stroke-width="1.5" stroke-dasharray="5 4"/>'+arrow(m[-6],m[-1])+arrow(m[6],m[0])
# gh / pb brackets
by=P(0,371)[1]
def br(x0,y0,x1,y1,t):
    a,b=P(x0,y0),P(x1,y1);d=f'M{a[0]},{a[1]+3}V{by}H{b[0]}V{b[1]+3}'
    return f'<path d="{d}" fill="none" stroke="#fff" stroke-width="5"/><path d="{d}" fill="none" stroke="{TEXT}" stroke-width="1.6"/>'+halo((a[0]+b[0])/2,by+20,t,17.5,700,TEXT,'middle')
g+=br(281.5,355,331,361,'gh')+br(333.5,361,409,356,'pb')
# points
for n,x,y,dx,dy,a in(('Aa',347,303,-13,0,'end'),('Ba',372.5,272,-13,0,'end'),('Ap',357.8,302,14,12,'start'),('Bp',382,261.5,14,12,'start'),('C',401.5,225.4,-13,21,'end'),('D',417,187.5,15,-2,'start')):
    X,Y=P(x,y);g+=f'<circle cx="{X}" cy="{Y}" r="6.6" fill="{BLUE}" stroke="#fff" stroke-width="1.8"/>'+halo(X+dx,Y+dy,n,20,700,BLUE,a)
L=''.join(lab(150,ty,*P(x,y),[t],a='end') for t,ty,x,y in(('Uterus',196,290,172),('Bladder',300,262,236),('Pubic symphysis',470,226,290),('Urethra',560,296,334)))
L+=lab(150,620,*P(258,360),['Labium minus'],a='end')
L+=lab(752,372,*P(440,252),['Rectum'])+lab(752,268,*P(399,213),['Cervix'])
L+=lab(752,360,*P(436,204),['Rectouterine','pouch']) if 0 else ''
L+=lab(752,560,*P(410,351),['Anus'])
tx=850
K=T(tx,132,'Six points',17.5,650)
for i,(a,b) in enumerate((('Aa','anterior wall, 3 cm proximal to the meatus'),('Ba','lowest point of the upper anterior wall'),('C','cervix or vaginal cuff'),('D','posterior fornix'),('Bp','lowest point of the upper posterior wall'),('Ap','posterior wall, 3 cm proximal to the hymen'))): K+=T(tx,160+i*24,a,15.5,700,BLUE)+T(tx+32,160+i*24,b,15,400,'#443B39')
K+=T(tx,326,'Three lengths',17.5,650)
for i,(a,b) in enumerate((('gh','genital hiatus'),('pb','perineal body'),('tvl','total vaginal length (dashed, in the canal)'))): K+=T(tx,354+i*24,a,15.5,700)+T(tx+32,354+i*24,b,15,400,'#443B39')
K+=T(40,838,'*Stage 0 requires all normal points. Stage III or IV depends on tvl minus 2 cm.',15,400,SUB)+T(40,860,'Measured at maximal strain, except tvl, which is measured with the prolapse reduced.',15,400,SUB)
O=T(178,122,'Anterior',15,400,SUB)+T(734,122,'Posterior',15,400,SUB,'end')
(H/'popq-points.svg').write_text(page(880,'POP-Q: six points and three lengths','Midsagittal female pelvis. Positions are in cm from the hymen: negative above it, positive below it.',art+g+L+K+O,defs))
