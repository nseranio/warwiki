from chartlib import *
import math
sig=lambda x:1/(1+math.exp(-x))
normal=lambda t:25*math.exp(-((t-9)**2)/(2*5.2**2))*sig((t-1.8)/0.9)
obstr=lambda t:8*sig((t-4)/1.0)*sig((35-t)/1.5)
P=Plot(120,130,1100,560,40,30)
b=P.frame(range(0,41,5),range(0,31,5),'Time (s)','Flow rate (mL/s)')
y15=P.Y(15)
b+=f'<path d="M{P.x0},{f(y15)}H{P.x1}" stroke="{GREY}" stroke-width="1.4" stroke-dasharray="7 6"/>'
b+=P.curve(obstr,0,40,.25,RED,3.4,'rgba(181,53,45,.10)')+P.curve(normal,0,40,.25,BLUE,3.4,'rgba(24,95,165,.10)')
b+=P.axes()
b+=halo(P.x1-10,f(y15-10),'15 mL/s reference line, not a diagnostic cutoff',15,400,GREY,'end')
tq=max((normal(t/100),t/100) for t in range(0,4000))[1]
b+=dot(P.X(tq),P.Y(normal(tq)),BLUE)+dot(P.X(18),P.Y(obstr(18)),RED)
b+=halo(f(P.X(tq)+16),f(P.Y(25)-4),'Smooth bell-shaped curve',17.5,650,BLUE)+halo(f(P.X(tq)+16),f(P.Y(25)+18),'Qmax about 25 mL/s',15.5,400,SUB)
b+=halo(f(P.X(21.5)),f(P.Y(8)-36),'Low plateau',17.5,650,RED)+halo(f(P.X(21.5)),f(P.Y(8)-14),'Qmax about 8 mL/s, prolonged, nonspecific',15.5,400,SUB)
b+=f'<path d="M40,650H1160" stroke="{RULE}"/>'+T(40,682,'Both curves are invented examples. Voided volume and clinical context affect interpretation.',15.5,400,SUB)
write('uroflowmetry',page(706,'Uroflowmetry: two curve shapes','Free flow alone cannot distinguish obstruction from weak detrusor contraction.',b))
