"""Data for Figure 1 (transition.csv, plotted by the TeX source) and a preview plot
transition.pdf. Requires reportlab and mpmath.
All curves are theoretical scaling limits. There are no fitted parameters.
"""
from pathlib import Path
import csv
import mpmath as mp
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
mp.mp.dps=38
def terms(r):
    a=1/(2*mp.sqrt(r))
    p=mp.sqrt(mp.pi)*a*mp.exp(a*a)*mp.erfc(a)
    weighted=(1-p)/(2*r)
    b=1/(2*r)
    cross=b*mp.exp(b)*mp.e1(b)
    return p,weighted,cross
def verify():
    for r in [mp.mpf(v) for v in ('0.01','0.1','1','10','100')]:
        p,w,h=terms(r)
        for got,want in [(p,mp.quad(lambda x:mp.exp(-x-r*x*x),[0,1,mp.inf])),
                         (w,mp.quad(lambda x:x*mp.exp(-x-r*x*x),[0,1,mp.inf])),
                         (h,mp.quad(lambda x:mp.exp(-x)/(1+2*r*x),[0,1,mp.inf]))]:
            if not abs(got-want)<mp.mpf('1e-30'):
                raise SystemExit('closed form disagrees with quadrature at h=%s'%r)
def plot():
    base=Path(__file__).resolve().parent
    points=[]
    for i in range(241):
        r=mp.power(10,mp.mpf(i)/60-2)
        points.append((float(r),*map(float,terms(r))))
    with (base/'transition.csv').open('w',newline='') as f:
        w=csv.writer(f)
        w.writerow(['h','ordinary','size_biased','pair_integral_I'])
        w.writerows(points)
    c=canvas.Canvas(str(base/'transition.pdf'),pagesize=(450,202),invariant=1)
    c.setTitle('Probability that initial rotations suffice')
    def line(x,y,u,v,color,width):
        c.setLineWidth(width);c.setStrokeColor(HexColor(color));c.line(x,y,u,v)
    def label(x,y,s,size=9,color='#3A3540',font='Helvetica',way='drawString'):
        c.setFont(font,size);c.setFillColor(HexColor(color));getattr(c,way)(x,y,s)
    teal='#086B65';plum='#78355D';grid='#DBD8DC'
    X=lambda i:34+392*i/240
    Y=lambda v:27+141*v
    for i in range(5):
        y=Y(i/4)
        line(34,y,426,y,grid,.55)
        label(26,y-3,str(25*i)+'%',8.5,way='drawRightString')
    for i,s in enumerate(['0.01','0.1','1','10','100']):
        x=X(i*60)
        line(x,27,x,168,'#C0A185' if i==2 else '#EDE9EC',.8 if i==2 else .45)
        label(x,14,s,9,way='drawCentredString')
    label(230,1.6,'h = N² / n   (logarithmic scale)',9,way='drawCentredString')
    for j,color in [(1,teal),(2,plum)]:
        dash=[4,2.6] if j==2 else []
        c.setDash(dash)
        for x in [35 if j==1 else 223]:
            line(x,189,x+20,189,color,1.9)
            label(x+25,186,'Ordinary markets' if j==1 else 'Markets weighted by stable count',9,color,'Helvetica-Bold')
        c.setLineWidth(2);c.setStrokeColor(HexColor(color))
        path=c.beginPath();path.moveTo(X(0),Y(points[0][j]))
        for i,pt in enumerate(points[1:],1):
            path.lineTo(X(i),Y(pt[j]))
        c.drawPath(path)
        c.setDash([])
        y=Y(points[120][j])
        c.setFillColor(HexColor(color));c.circle(X(120),y,2.8,fill=1,stroke=0)
        label(X(120)+7,y+3,'%.1f%%'%(100*points[120][j]),9,color,'Helvetica-Bold')
    c.showPage();c.save()
if __name__=='__main__':
    verify()
    plot()
    print('Three functions matched independent quadrature at each of five arguments.')

