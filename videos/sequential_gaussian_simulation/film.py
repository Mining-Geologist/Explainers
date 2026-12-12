"""Where gold could be. Projection and annotations in 1600 x 900 design units."""
from ink import *
import model as m
import json
from scipy.special import ndtr
from scipy.ndimage import label
from collections import deque
base=Path(__file__).resolve().parent
A=np.load(base/'data/all.npz')
paths,u,eps,means,sds,sim,gold=[A[x] for x in ('paths','uniform','eps','means','sds','scores','gold')]
F=m.fixed;Q=m.Q;L=m.P;XY=m.grid
ab=F[:2];ids=np.array([*ab,Q,L])
mid=np.array([120.,80.,0.])
measure=np.isin(np.arange(425),F)
prob=(gold>=2).mean(0);exp=gold.mean(0)
hits=np.array([m.connected(x) for x in gold])
assert hits.sum()==110 and (gold[:,Q]>=2).sum()==111
pal=np.array([rgb(x) for x in '212e55 226598 25b7b5 91dcad ffe380 f59943 f75337'.split()])
def au(x):return ramp(np.interp(x,[0,.4,.9,1.5,2,3.5,6],np.arange(7)),0,6,pal)
def cold(x):return ramp(x,-2.5,2.5,np.array([rgb(x) for x in '355bac 31a8d7 98e2db faae59 ed5541'.split()]))
def pct(x):return ramp(x,0,1,np.array([rgb(x) for x in '212647 594299 ab5c9c ff9068 ffe899'.split()]))
def xyz(z=0):return np.column_stack([XY,np.broadcast_to(z,425)])
def walk(g):
    seen={int(ab[0]):None};todo=deque(seen);h=[]
    while todo:
        k=todo.popleft();h.append(k)
        if k==ab[1]:break
        for j in (k+1,k-1,k-25,k+25):
            if j not in seen and 0<=j<len(g) and g[j]>=2 and np.linalg.norm(XY[k]-XY[j])==10:
                todo.append(j);seen[j]=k
    route=[]
    if ab[1] in seen:
        j=ab[1]
        while j is not None:route.append(j);j=seen[j]
    return np.array(h,int),np.array(route[::-1],int)
routes=[walk(r) for r in gold]
assert all(bool(len(route))==b for (h,route),b in zip(routes,hits))
chapters=['Where gold could be','A gap in the drilling','Sort the grades','From rank to probability','Normal scores','One pair of samples','The experimental variogram','A spherical model','Choose a range','From variance to covariance','Choose a path','Simple kriging','The conditional mean','The conditional variance','A random draw','What Q tells us about P','Update the distribution','One complete realization','Back to gold grades','Beyond the samples','Change the seed','Probability and mean','Check the simulations','Does the gold connect?']
def lerp(t,a,b):return ease((t-a)/(b-a))
def point(s,p,c,r=9,alpha=1):
    if alpha<.004:return
    s.dot(p,r+3,INK,alpha);s.dot(p,r,c,alpha,True)
def circle(s,p,r,c,a=1,w=2):
    if a>.002 and r>0:s.c.drawCircle(*p[:2],r,paint(c,a,w))
def reveal(s,xy,t,c,w=3,a=1):
    z=lim(t)*(len(xy)-1);i=int(z)
    if t>0 and len(xy)>1:s.line(np.vstack([xy[:i+1],mix(xy[i],xy[min(i+1,len(xy)-1)],z-i)]),c,w,a)
def cam(s,az=.0,el=1.571,span=204,cx=1085,cy=467,target=mid):
    s.camera(target,span,az,el,cx,cy)
def plane(s,a=.4):
    u=xyz().reshape(17,25,3)
    edges=np.concatenate([u[:,[0,-1]],u[[0,-1]].transpose(1,0,2)])
    s.lines(s.p(edges),D,1.25,a)
    s.dots(xyz(),1.45,D,a)
def pins(s,z=0,a=1,labels=True):
    pts=s.p(xyz(z)[F])
    for i,p in enumerate(pts):
        circle(s,p,6.8,W,a,2.5)
        if i<2:
            circle(s,p,13,G,a,2)
            if labels:s.txt(p[0],p[1]-20,'AB'[i],23,W,a,1,.5)
def relief(s,values,fn=au,h=9,alpha=1,mask=None):
    if mask is None:mask=np.ones(425,bool)
    heights=2+np.maximum(values,0)*h
    pos=xyz(heights/2)[mask]
    col=fn(values[mask]);size=np.column_stack([np.full(len(pos),9.76),np.full(len(pos),9.76),heights[mask]])
    inds=[1,2+2*int(s.eye[1]>0),3+2*int(s.eye[0]<0)]
    qu=pos[:,None,None,:]+size[:,None,None,:]*cube[faces[inds]][None]
    colors=(col[:,None,:]*np.array([1,.55,.72])[None,:,None])
    s.solid(qu.reshape(-1,4,3),colors.reshape(-1,3),alpha,False)
    return heights
def scale(s,fn,lo,hi,label,x=78,y=765,width=436,alpha=1):
    s.txt(x,y-16,label,21,M,alpha)
    for i,c in enumerate(fn(np.linspace(lo,hi,100))):
        s.c.drawRect(skc(x+i*width/100,y,width/100+.4,9),paint(c,alpha))
    for t in np.linspace(0,1,4 if hi==6 else 5):
        s.txt(x+t*width,y+38,f'{mix(lo,hi,t):g}',18,W,alpha,3,.5)
def graph(s,x0,y0,w,h,xlim,ylim,xt,yt,xlab,ylab):
    def at(x,y):return np.stack(np.broadcast_arrays(x0+w*(np.asarray(x)-xlim[0])/(xlim[1]-xlim[0]),y0-h*(np.asarray(y)-ylim[0])/(ylim[1]-ylim[0])),-1)
    for v in yt:
        q=at(xlim[0],v);s.line([q,at(xlim[1],v)],D,1,.28)
        s.txt(q[0]-12,q[1]+7,f'{v:g}',19,M,1,3,1)
    s.line([[x0,y0-h],[x0,y0],[x0+w,y0]],D,2)
    for v in xt:
        q=at(v,ylim[0]);s.line([q,q+[0,7]],D,2);s.txt(*[q[0],q[1]+30],f'{v:g}',19,M,1,3,.5)
    s.txt(x0,y0-h-28,ylab,23,M);s.txt(x0+w,y0+72,xlab,23,M,1,0,1)
    return at
def bell(s,mean=0,sd=1,k=None,col=C,alt=None,x0=708,y0=634,w=786,h=385,title='Probability density',pname='Score  z',area=True):
    at=graph(s,x0,y0,w,h,(-3.4,3.6),(0,.62),range(-3,4),[0,.2,.4,.6],pname,title)
    def phi(x,m,d):return np.exp(-.5*((x-m)/d)**2)/(np.sqrt(2*pi)*d)
    x=np.linspace(-3.4,3.6,350)
    if alt is not None:s.line(at(x,phi(x,*alt)),D,2.8,.8)
    if k is not None:
        v=np.linspace(-3.4,k,260)
        if area:s.line(np.vstack([at(-3.4,0),at(v,phi(v,mean,sd)),at(k,0)]),col,1,.23,True)
    s.line(at(x,phi(x,mean,sd)),col,4)
    center=at(mean,phi(mean,mean,sd));s.line([center,at(mean,0)],col,1.8,.85)
    if k is not None:
        pt=at(k,phi(k,mean,sd));s.line([pt,at(k,0)],G,3);point(s,pt,G,7)
        s.txt(pt[0]+33,pt[1]-29,f'{k:.5f}',23,G,1,3,.5)
    return at
def stage(s,i,t,sec):
    def e(a,b):return lerp(t,a,b)
    def on(a):return e(a,a+.055)
    def gate(a,b):return on(a)*(1-e(b-.055,b))
    def title(z,y=205,alpha=1,sz=54):
        for k,line in enumerate(z.split('|')):s.txt(74,y+62*k,line,sz,W,alpha,2,0,550)
    def row(y,z,c=W,start=0,size=29,f=0,alpha=None):
        v=on(start) if alpha is None else alpha
        s.txt(77,y+10*(1-v),z,size,c,v,f,0,540)
    def foot(z,v=1):
        s.txt(800,850,z,25,M,v,0,.5,1460)
    def tag(x,y,z,c=W,size=25,v=1):s.txt(x,y,z,size,c,v,1,.5)
    if i>0:
        s.txt(76,79,'%02d'%i,21,G,1,3);s.line([[119,72],[167,72]],D,1.5);s.txt(186,79,chapters[i].upper(),21,C,1,1)
    # Same map scale on both sides, identical point measurements.
    if i==0:
        s.txt(800,108,'Where gold could be',67,W,1,2,.5)
        s.txt(800,160,'S E Q U E N T I A L    G A U S S I A N    S I M U L A T I O N',20,C,1,1,.5)
        for j,cx in [(2,410),(0,1190)]:
            cam(s,-.38+.55*t,.74+.59*e(.17,.74),372-12*e(.2,.9),cx,470)
            z=relief(s,gold[j],h=10-9*e(.3,.72))
            pins(s,z,on(.06),False)
            route=routes[j][1]
            if len(route):
                v=e(.32,.56);path=s.p(xyz(z)[route]);reveal(s,path,v,INK,10);reveal(s,path,v,G,5)
            for k in ab:circle(s,s.p(xyz(z)[k]),13+9*sin(t*20)**2,G,on(.2),2.7)
            tag(cx,778,'Seed '+str(m.seeds[j]),M,23)
        foot('Both honour the same 20 samples. Which map is wrong?',on(.54))
    elif i==1:
        title('One horizontal|slice')
        row(365,'240 × 160 m     /     10 m grid',C,.1)
        row(434,'20 point samples',W,.2,33)
        row(483,'One domain, exact measurements',M,.32,25)
        row(573,'A     2.15 g/t',G,.52,30,3)
        row(620,'B     3.40 g/t',G,.59,30,3)
        cam(s,-.20*(1-e(0,.67)),1.15+.42*e(0,.57),274-9*e(.2,.7),1072)
        plane(s);z=relief(s,gold[2],h=5*(1-e(0,.3)),alpha=1-e(.02,.31),mask=~measure)
        pins(s,0,on(.12))
        for j,k in enumerate(F):s.dot(s.p(xyz()[k]),4,au(m.obs[j]),on(.15))
        for k in [205,Q,207]:
            p=s.p(xyz()[k]);circle(s,p,11+2*sin(17*t+k),G,on(.7),2.2)
        foot('Can we go from A to B at 2 g/t or higher?',on(.69))
    elif i==2:
        title('The grade|distribution')
        row(374,'Gold  /  grams per tonne',M)
        row(450,'0.08  to  5.80 g/t',G,.1,37,3)
        row(534,'Sort from low to high.',W,.35)
        row(603,'1 / 20  =  5% per sample',C,.54,30,3)
        cam(s,0,pi/2,265,1072);plane(s,.38*(1-e(.0,.22)))
        start=s.p(xyz()[F])[:,:2]
        s.line([[660,692],[1510,692]],D,1.5,on(.1))
        for j,g in enumerate(m.obs):
            dest=np.array([693+j*41,688-g*74])
            b=e(.31,.60);end=dest+[41*(m.rank[j]-1-j),-sin(pi*b)*(28+(j%4)*15)]
            x,y=mix(start[j],mix(dest,end,b)+[0,-sin(pi*b)*(25+10*(j%4))],e(.03,.24))
            s.line([[x,688],[x,y]],au(g),15,on(.18))
            point(s,[x,y],au(g),8)
            if j<2 or g==5.8:tag(x,y-26,chr(65+j),G if j<2 else M,20)
            s.txt(x,727,str(m.rank[j]),18,M,on(.61),3,.5)
        tag(1080,779,'Rank',M,21,on(.62))
        foot('Uneven drilling may call for declustering weights.',on(.75))
    elif i==3:
        title('Sample A')
        row(287,'2.15 g/t    •    rank 17 of 20',G,.02,30)
        for j in range(20):
            x=77+j*25;s.c.drawRect(skc(x,353,22,30),paint(G if j==16 else D,1 if j==16 else .5))
        row(446,'80%  →  85%',M,.21,30,3)
        row(516,'p = (rank − ½) / n',W,.37,36,2)
        row(593,'= (17 − 0.5) / 20',C,.46,31,3)
        row(673,'= 0.825',G,.56,45,2)
        v=.80+.05*e(.14,.35)-.025*e(.37,.52);k=m.ndtri(v)
        s.line([[77+500*v,347],[77+500*v,392]],W,2,on(.13))
        b=e(.57,.88)
        bell(s,k=k if b else None)
        if b:
            atx=708+786*(k+3.4)/7
            pos=mix(np.array([489.,362.]),np.array([atx,634]),b)
            point(s,pos,G,6,gate(.57,.99))
        tag(1080,172,f'Area to the left    {100*v:.2f}%',G,28,on(.15))
        foot('The midpoint keeps even the smallest and largest ranks away from 0 and 1.',on(.7))
    elif i==4:
        title('Keep the rank')
        row(295,'z = Φ⁻¹(p)',C,0,44,2)
        row(384,'A   0.825 → 0.934589',G,.03,30,3)
        row(442,'B   0.925 → 1.439531',W,.18,30,3)
        row(542,'Mean 0   •   Variance 1',C,.46,28)
        row(590,'Assumed Gaussian population',M,.51,24)
        k=mix(m.z[0],m.z[1],e(.13,.28))
        at=bell(s,k=k)
        for j,x in enumerate(m.scores):
            pos=at(x,0);s.line([pos,pos-[0,32]],G if j in (16,18) else C,3,on(.29+.012*j))
            point(s,pos-[0,32],G if j in (16,18) else C,4,on(.29+.012*j))
        foot('Normal margins alone do not establish a joint Gaussian distribution.',on(.58))
    elif i==5:
        title('How different?')
        zz=e(.08,.37)
        cam(s,0,pi/2,mix(271,58,zz),1074,437,mix(mid,np.array([25,15,0]),zz))
        s.c.save();s.c.clipRect(skc(637,126,923,640))
        plane(s,.29);pins(s,0,.3,False)
        pts=s.p(xyz()[F])[:,:2]
        for j,p in enumerate(pts):s.dot(p,7,cold(m.z[j]))
        a,b=pts[2],pts[3];c=np.array([b[0],a[1]])
        reveal(s,np.array([a,c,b]),e(.14,.4),M,2)
        reveal(s,np.array([a,b]),e(.08,.21),G,4)
        tag(*[a[0]-15,a[1]+32],'C',G,22);tag(b[0],b[1]-22,'D',G,22)
        tag((a[0]+c[0])/2,c[1]+40,'30 m',M,22,on(.29))
        tag(b[0]+51,(b[1]+c[1])/2,'10 m',M,22,on(.31))
        tag(a[0]+20,a[1]-64,'−1.150349',C,21,on(.48))
        tag(b[0],b[1]-66,'+0.062707',G,21,on(.55))
        dot=mix(a,b,e(.34,.55));point(s,dot,G,6,gate(.29,.63))
        s.c.restore()
        row(294,'C (10, 10)     D (40, 20)',M,.1,27,3)
        row(362,'h = √(30² + 10²)',C,.23,33,2)
        row(421,'= 31.622777 m',C,.31,29,3)
        row(511,'½ [z(C) − z(D)]²',W,.47,37,2)
        row(580,'½ (−1.150349 − 0.062707)²',W,.59,26,3)
        row(675,'0.735753',G,.74,49,2)
        foot('Every pair contributes one distance and one half squared difference.',on(.54))
    elif i in (6,7,8):
        at=graph(s,715,660,774,448,(0,108),(0,1.65),[0,20,40,60,80,100],[0,.5,1,1.5],'Separation  h  /  m','Semivariance  γ(h)')
        xx=np.linspace(0,108,330)
        if i==6:
            title('Six pairs')
            row(285,'25 m ≤ h < 35 m',C,.08,31)
            nt=6*e(.16,.45)
            for j,v in enumerate(np.where(m.bins==3)[0]):
                a=lim(nt-j);k,l=m.I[v],m.J[v]
                row(345+j*41,f'{chr(65+k)}–{chr(65+l)}    {m.dist[v]:6.3f} m     {m.sq[v]:.6f}',G if j==0 else W,size=24,f=3,alpha=a)
                pos=mix(np.array([535,337+j*41]),at(m.dist[v],m.sq[v]),e(.33+.038*j,.52+.038*j))
                pos=mix(pos,at(m.sep[0],m.gam[0]),e(.64,.74))
                point(s,pos,G,5,a)
            s.line([at(25,0),at(25,1.65),at(35,1.65),at(35,0)],C,2,gate(.05,.79))
            row(642,'2.247573 / 6 = 0.374595',G,.48,29,3)
            row(711,'Mean h = 31.352314 m',C,.59,27,3)
            foot('94 of 190 distinct pairs have h < 105 m. The remaining pairs are outside the fit.',on(.8))
        if i==7:
            title('A model of|continuity')
            row(377,'Nugget  0      Sill  1',C,.17)
            row(451,'u = min(h / R, 1)',W,.31,32,2)
            row(522,'γ(h) = 1.5u − 0.5u³',W,.4,34,2)
            rad=50-20*e(.67,.76)+60*e(.76,.88)-40*e(.88,1)
            row(623,f'R = {rad:.1f} m',G,.32,36,3)
            reveal(s,at(xx,1-m.cov(xx,rad)),e(.25,.73),C,4.5)
            s.line([at(rad,0),at(rad,1)],G,2,on(.55));point(s,at(rad,1),G,6,on(.55))
            s.line([at(0,1),at(108,1)],C,2,on(.24)*.6)
            foot('The fitted sill is the model variance. Individual bins may rise above it.',on(.36))
        elif i==8:
            title('Fit by pair count',sz=48)
            row(278,'E = Σ Nᵢ [γᵢ − γ(hᵢ)]² / Σ Nᵢ',W,0,28,2)
            row(335,'Range          Weighted error',M,.04,23,3)
            sel=min(6,int(7*e(.025,.55))) if t<.59 else 2
            for j,r in enumerate(m.radii):
                row(388+43*j,f'{r:2d} m            {m.err[j]:.6f}',G if sel==j else W,.05+.048*j,26,3)
            rad=m.radii[sel]
            s.line(at(xx,1-m.cov(xx,rad)),C,4)
            for h,g,n in zip(m.sep,m.gam,m.n):
                s.line([at(h,g),at(h,1-m.cov(h,rad))],R,3)
                xy=at(h,g);s.txt(xy[0],xy[1]-19,f'{n}',19,M,1,3,.5)
            row(724,'Lowest error at 50 m',G,.58,30)
            foot('The closest pair is 30 m apart. Short-range behaviour is poorly constrained.',on(.63))
        for j,(h,g) in enumerate(zip(m.sep,m.gam)):
            a=on(.67+.033*j) if i==6 else 1
            point(s,at(h,g),G,6.5,a)
    elif i==9:
        title('Covariance')
        row(292,'C(h) = 1 − γ(h)',C,.03,40,2)
        row(396,'h = 20 m    C = 0.432',G,.20,28,3)
        row(458,'h = 40 m    C = 0.056',G,.38,28,3)
        row(557,'h ≥ 50 m    C = 0',M,.67,28,3)
        b=e(.47,.67)
        if b<1:
            s.c.save();s.c.saveLayerAlpha(None,round(255*(1-b)))
            at=graph(s,705,646,786,425,(0,80),(0,1.08),[0,20,40,60,80],[0,.25,.5,.75,1],'Separation  /  m','γ(h)  →  C(h)')
            x=np.linspace(0,80,250);z=m.cov(x,50)
            s.line(at(x,mix(1-z,z,e(.03,.20))),C,4)
            for r,start in [(20,.20),(40,.38)]:
                p=at(r,m.cov(r,50));s.line([p,at(r,0)],G,2,on(start));point(s,p,G,7,on(start))
            s.c.restore()
        if b>0:
            cam(s,-.38+.94*t,.57+.28*t,160,1084,502,np.zeros(3))
            rr=np.linspace(.01,68,50);aa=np.linspace(0,2*pi,110)
            r,o=np.meshgrid(rr,aa);z=m.cov(r,50);q=np.stack([r*cos(o),r*sin(o),z*50],2)
            s.solid(quads(q),ramp(z[:-1,:-1].ravel(),0,1,np.array([rgb('223456'),C,G])),b,False)
            for j in [10,20,30,40,50]:s.path(ring(j,50*m.cov(j,50)),G if j==50 else W,2,b*(1 if j==50 else .45))
            r=65*e(.59,1);s.path(ring(r,m.cov(r,50)*50),G,4,b)
            tag(1080,819,'Radius of direct influence    50 m',C,23,b)
    elif i==10:
        title('A visit to|every point')
        row(365,'425 nodes − 20 samples',M)
        row(421,'405 locations to simulate',C,.03,29)
        row(500,'1    Q   (60, 80)',G,.13,28,3)
        row(554,'2    P   (60, 90)',P,.27,28,3)
        row(633,'Then 403 in random order',W,.39,27)
        z=e(.47,.89)
        cam(s,0,pi/2,mix(275,100,z),1073,465,mix(mid,np.array([60,82,0]),z))
        s.c.save();s.c.clipRect(skc(632,132,930,652))
        plane(s);pins(s,0,1-z)
        for k in F:s.dot(s.p(xyz()[k]),6,cold(m.z[np.where(F==k)[0][0]]),1-z)
        jj=paths[2,2:2+int(403*e(.32,.59))]
        s.dots(xyz()[jj],3,C,gate(.31,.62))
        if len(jj):s.path(xyz()[jj[-6:]],C,1.5,gate(.32,.58))
        for j,k in enumerate(ids):
            pt=s.p(xyz()[k]);v=[z,z,on(.13),on(.26)][j]
            point(s,pt,[C,C,G,P][j],10,v)
            tag(pt[0]+([-20,20,0,0][j])*(1-z),pt[1]+(-24 if j==3 else 41),'ABQP'[j],[C,C,G,P][j],24,v)
        s.c.restore()
        foot('All other observations lie at least 50 m from A, B, Q and P.',on(.59))
    elif i in [11,12,15]:
        # Magnified local configuration. The same nodes persist through the solve.
        cam(s,0,pi/2,67,1080,451,np.array([60,85,0]))
        pts=s.p(xyz()[ids])[:,:2];a,b,q,p=pts
        dest=p if i==15 else q
        if i==11:
            for j,pt in enumerate((a,b)):
                wave=e(.1,.65) if j==0 else e(.35,.92)
                circle(s,pt,268.65*wave,C,sin(pi*wave)*.57,1.8)
                circle(s,pt,268.65*wave*.77,C,sin(pi*wave)*.27,1.4)
        for j in range(2):
            reveal(s,np.array([pts[j],dest]),e(.02,.25),C,3)
            xy=(pts[j]+dest)/2
            tag(xy[0]+((j-.5)*38 if i==15 else 0),xy[1]-20,'22.36 m' if i==15 else '20 m',C,22,on(.18))
        for j,pt in enumerate(pts):
            v=1 if j!=3 or i==15 else 0
            point(s,pt,[C,C,G,P][j],10,v)
            tag(pt[0],pt[1]+(-27 if j==3 else 45),'ABQP'[j],[C,C,G,P][j],25,v)
        if i==11:
            title('Solve for weights',sz=47)
            row(287,'K w = c',C,.03,40,2)
            for j in range(2):
                for k in range(2):
                    s.txt(76+135*j,403+58*k,'1.000' if j==k else '0.056',29,C if j==k else G,on(.15 if j==k else .38),3)
                s.txt(350,403+58*j,'w'+('₁' if j==0 else '₂'),31,W,on(.06),2)
                s.txt(411,403+58*j,'=',30,W,on(.08))
                s.txt(465,403+58*j,'0.432',28,C,on(.58),3)
            row(563,'C(A,B) = C(40) = 0.056',G,.35,27,3)
            row(635,'C(A,Q) = C(B,Q)',C,.57,28,3)
            row(719,'By symmetry,  w₁ = w₂',W,.79,30)
            s.line([a+[0,82],a+[0,99],b+[0,99],b+[0,82]],G,2,on(.25))
            tag(1080,662,'40 m',G,23,on(.26))
            tag(1080,227,'Covariance between observations',M,22,gate(.28,.6))
            tag(1080,227,'Covariance with Q',C,24,on(.61))
            foot('The observations outside this group have zero weight at Q and P.',on(.19))
        elif i==12:
            title('Two contributions',sz=48)
            row(298,'(1 + 0.056) w = 0.432',M,0,28,3)
            row(374,'w = 0.432 / 1.056',W,.06,31,3)
            row(439,'= 0.409091',C,.17,36,3)
            row(541,'m = w z(A) + w z(B)',W,.29,33,2)
            row(613,'= 0.409091 × 2.374121',M,.39,27,3)
            row(698,'m = 0.971231',G,.45,41,2)
            for j,pt in enumerate([a,b]):
                tag(pt[0],pt[1]-83,f'{m.z[j]:.6f}',C,24)
                k=e(.22+.13*j,.48+.13*j)
                xy=mix(pt,dest,k*.66)-[0,sin(pi*k)*98+61]
                s.txt(xy[0],xy[1]-45,f'{m.H[Q,j]*m.z[j]:+.6f}',23,W,gate(.2+.13*j,.64),3,.5)
            tag(1080,242,'0.971231',G,38,on(.6))
            tag(1080,701,'Sum of weights    0.818182',M,24,on(.58))
            foot('Simple kriging uses a known population mean of zero. The weights can sum to less than one.',on(.53))
        else:
            title('Ten metres north',sz=49)
            row(294,'h = √(20² + 10²)',W,.02,30,2)
            row(354,'C(A,P) = C(B,P) = 0.373901',C,.12,25,3)
            row(418,'w = 0.373901 / 1.056',W,.22,26,3)
            row(480,'m₀ = 0.840612',P,.27,27,3)
            row(533,'v₀ = 1 − 2w × 0.373901',W,.32,25,3)
            row(583,'    = 0.735224',P,.36,26,3)
            row(668,'c = 0.704 − 2w × 0.432',W,.62,26,3)
            row(728,'  = 0.398081',G,.72,30,3)
            reveal(s,np.array([q,p]),e(.37,.52),G,3.4)
            tag(q[0]+61,q[1]-57,'10 m',G,21,on(.4))
            tag(1080,222,'C(Q,P) = 0.704',G,28,on(.45))
            tag(1080,694,'Residual covariance    0.398081',P,24,on(.71))
            foot('Conditioning on A and B removes the covariance they already explain.',on(.54))
    elif i==13:
        title('Spread around Q')
        row(296,'v = 1 − wᵀc',W,.08,38,2)
        row(374,'= 1 − 2 × 0.409091 × 0.432',M,.19,25,3)
        row(451,'v = 0.646545',C,.36,37,2)
        row(543,'σ = √v',W,.52,39,2)
        row(620,'σ = 0.804081',G,.62,37,2)
        v=mix(1,m.var[Q],e(.11,.48));sd=np.sqrt(v)
        at=bell(s,m.mu[Q],sd,alt=(m.mu[Q],1))
        lo,hi=m.mu[Q]-sd,m.mu[Q]+sd
        s.line([at(lo,.15),at(hi,.15)],G,3,on(.54))
        for x in (lo,hi):s.line([at(x,.13),at(x,.17)],G,3,on(.54))
        tag(1100,168,'Conditional mean    0.971231',G,24)
        foot('The kriging variance measures uncertainty in score units squared.',on(.58))
    elif i==14:
        title('Draw at Q')
        row(280,'Seed 102    /    first uniform',M)
        row(355,'U = 0.864286852',G,.08,31,3)
        row(424,'ε = Φ⁻¹(U) = 1.099784',W,.31,30,2)
        row(513,'z(Q) = m + σ ε',C,.58,37,2)
        row(576,'0.971231 + 0.804081 × 1.099784',W,.64,24,3)
        row(690,'1.855546',G,.77,50,2)
        k=e(.51,.74);mean=m.mu[Q]*k;sd=mix(1,sds[2,0],k)
        v=mix(.012,u[2,0],e(.08,.36))
        bell(s,mean,sd,mean+sd*m.ndtri(v),C,alt=(0,1))
        tag(1097,162,'Area to the left   %.4f%%'%(v*100),G,27)
        foot('Shift and scale the curve. The percentile stays fixed.',on(.45))
    elif i==16:
        title('Pass on the surprise',sz=46)
        row(286,'k = c / v(Q)',W,0,34,2)
        row(350,'0.398081 / 0.646545 = 0.615705',M,.07,25,3)
        row(425,'z(Q) − m(Q) = 0.884315',G,.19,28,3)
        row(497,'m(P) = m₀ + k [z(Q) − m(Q)]',W,.32,29,2)
        row(557,'= 1.385088',C,.47,33,3)
        row(626,'v(P) = v₀ − k c',W,.55,32,2)
        row(695,'σ(P) = √v(P) = 0.700088',P,.71,31,2)
        v=e(.32,.70);old=(m.mu[L],np.sqrt(m.var[L]))
        mean=mix(old[0],means[2,1],v);sd=mix(old[1],sds[2,1],v)
        at=bell(s,mean,sd,col=P,alt=old)
        tag(1104,155,'P   •   before and after observing Q',M,24)
        s.line([at(old[0],.29),at(mean,.29)],G,4)
        point(s,at(mean,.29),G,5)
        foot('This update is equivalent to solving again with Q included.',on(.72))
    elif i==17:
        v=e(.31,.38)
        if v<.67:
            s.c.save();s.c.saveLayerAlpha(None,round(255*(1-v/.67)))
            title('Draw at P')
            row(297,'U = 0.488590947',G,.02,29,3)
            row(376,'ε = −0.028602',M,.07,29,3)
            row(471,'1.385088 − 0.700088 × 0.028602',W,.12,24,3)
            row(577,'z(P) = 1.365064',P,.19,36,2)
            bell(s,means[2,1],sds[2,1],mix(means[2,1],sim[2,L],e(.03,.22)),P)
            s.c.restore()
        if v>.33:
            s.c.save();s.c.saveLayerAlpha(None,round(255*((v-.33)/.67)))
            count=2+int(403*e(.4,.97));k=paths[2,count-1]
            title('Draw and retain',alpha=e(.357,.39))
            row(290,'Seed 102',M,.36)
            row(377,f'{count:3d}  /  405 points',G,.36,32,3)
            row(456,'At this step',M,.4,23)
            for j,(name,num) in enumerate(zip(['m','σ','ε','z'],[means[2,count-1],sds[2,count-1],eps[2,count-1],sim[2,k]])):
                row(511+j*45,f'{name}    {num:+.6f}',W if j<3 else G,.39,25,3)
            cam(s,-.2+.22*t,1.35+.22*t,275,1071);plane(s)
            mask=measure.copy();mask[paths[2,:count]]=1
            zz=relief(s,sim[2],cold,h=0,mask=mask);pins(s,zz)
            circle(s,s.p(xyz(zz)[k]),16,W,gate(.39,.99),3)
            scale(s,cold,-2,2,'Gaussian score  /  z')
            foot('At each node, solve K w = c, then draw z = wᵀ zₖ + √(1 − wᵀ c) ε.  Here zₖ collects all known scores.',on(.46))
            s.c.restore()
    elif i==18:
        title('Invert the table')
        row(289,'Q     z = 1.855546',G,.08,28,3)
        row(357,'Score             Gold (g/t)',M,.21,25,3)
        for j in (0,1):
            row(411+50*j,f'{m.scores[j-2]:.6f}            {m.grades[j-2]:.2f}',W,.25+j*.05,26,3)
        row(532,'f = (z − z₁₉) / (z₂₀ − z₁₉)',W,.38,30,2)
        row(591,'  = 0.799363',C,.49,27,3)
        row(656,'3.40 + f × (5.80 − 3.40)',W,.61,26,3)
        row(730,'5.318471 g/t',G,.78,39,2)
        at=graph(s,715,672,774,452,(-2.25,2.25),(0,6.1),[-2,-1,0,1,2],[0,2,4,6],'Gaussian score  /  z','Gold grade  /  g/t')
        s.line(at(m.scores,m.grades),C,3)
        for p0 in at(m.scores,m.grades):s.dot(p0,5,C)
        w=e(.31,.61);x=mix(m.scores[-2],sim[2,Q],w);y=m.back(x)
        s.line([at(x,0),at(x,y),at(-2.25,y)],G,2.5,on(.3))
        point(s,at(x,y),G,8,on(.28))
        foot('Interpolate linearly in normal score between consecutive entries.',on(.35))
    elif i==19:
        v=e(.65,.72)
        if v<.67:
            s.c.save();s.c.saveLayerAlpha(None,round(255*(1-v/.67)))
            title('Choose the tails')
            row(294,'Below  −1.959964',C,.1,28)
            row(370,'g = 0.08 Φ(z) / 0.025',W,.17,32,2)
            row(472,'Above  +1.959964',G,.34,28)
            row(545,'g = 5.80 + 1.20 (z − 1.959964)',W,.41,26,2)
            row(658,'Tail choices affect extremes.',M,.54,25)
            at=graph(s,711,648,785,450,(-3.7,3.7),(0,8),range(-3,4),[0,2,4,6,8],'Gaussian score  /  z','Gold grade  /  g/t')
            s.line(at(m.scores,m.grades),W,3)
            for j in [-1,1]:
                z=np.linspace(j*m.scores[-1],j*3.6,60);col=C if j==-1 else G
                reveal(s,at(z,m.back(z)),e(.11 if j==-1 else .36,.34 if j==-1 else .56),col,5)
                point(s,at(z[0],m.back(z[0])),col,6)
            s.c.restore()
        if v>.33:
            s.c.save();s.c.saveLayerAlpha(None,round(255*((v-.33)/.67)))
            title('Back in g/t',alpha=e(.69,.72))
            row(314,'20 of 20 samples match.',C,.70)
            row(396,'Q    5.318471 g/t',G,.76,30,3)
            row(458,'P    3.206868 g/t',W,.8,30,3)
            cam(s,-.34*e(.64,1),1.57-.66*e(.65,1),324,1060,491)
            z=relief(s,gold[2],h=8*e(.69,.95));pins(s,z)
            scale(s,au,0,6,'Gold  /  g/t');s.c.restore()
    elif i==20:
        k=2 if t<.23 else 0
        count=int(405*(1-e(.03,.205))) if k else int(405*e(.24,.53))
        mask=measure.copy();mask[paths[k,:count]]=1
        title('Keep the data')
        row(301,'Same model and sample values',M)
        row(393,f'Seed   {m.seeds[k]}',C,0,34,3)
        if count:
            row(479,f'Q   {gold[k,Q]:.6f} g/t',G,size=31,f=3,alpha=(1-e(.05,.18) if k else on(.28)))
        row(574,'A and B are separated.',W,.6)
        cam(s,-.34+.7*t,.91+.50*e(.42,.9),324,1058,493);plane(s,.32)
        z=relief(s,gold[k],h=8,mask=mask);pins(s,z)
        if count:circle(s,s.p(xyz(z)[Q]),16,G,on(.3),3)
        scale(s,au,0,6,'Gold  /  g/t')
        foot('Each realization is one joint draw over the entire grid.',on(.58))
    elif i==21:
        count=min(200,1+int(199*e(.0,.32)));n=int((gold[:count,Q]>=2).sum())
        title('Count exceedances' if t<.62 else 'Average the grades',sz=46)
        row(294,f'{count} realizations',C,0,28)
        row(377,f'Q    {n:3d} / {count:3d}',W,.07,31,3)
        row(450,f'P(g ≥ 2) ≈ {100*n/count:.1f}%',G,.18,32,2)
        row(537,'Mean of grades at Q',W,.62,25)
        row(591,'2.829167 g/t',G,.66,31,3)
        row(648,'Back-transform of m(Q)',M,.74,25)
        row(698,'2.234914 g/t',M,.8,27,3)
        v=e(.59,.68)
        cam(s,.36-.5*t,1.41-.5*e(.56,1),320,1064,486)
        values=(gold[:count]>=2).mean(axis=0)
        if v<1:
            z=relief(s,values,pct,h=24,alpha=1-v)
            scale(s,pct,0,1,'Fraction reaching 2 g/t',alpha=1-v)
        if v>0:
            z=relief(s,exp,h=8,alpha=v)
            scale(s,au,0,6,'Mean gold grade  /  g/t',alpha=v)
        pins(s,z,1,False);pt=s.p(xyz(z)[Q]);circle(s,pt,14,G,1,3);tag(pt[0],pt[1]-26,'Q',G,22)
        foot('A nonlinear back transformation changes what averaging means.',on(.65))
    elif i==22:
        title('Check the draws')
        row(295,'20 × 200 exact matches',C,.035,31)
        row(389,'Q        Model      200 runs',M,.18,24,3)
        row(458,'Mean     0.97123     1.03317',W,.26,25,3)
        row(518,'Variance 0.64655     0.68827',W,.32,25,3)
        row(614,'One point at a time',G,.63,30)
        row(666,'cannot check a whole route.',M,.68,27)
        at=graph(s,710,659,777,444,(-2.25,4.25),(0,.84),range(-2,5),[0,.2,.4,.6,.8],'Score at Q','Density  /  200 conditional draws')
        x=np.linspace(-2.25,4.25,250);s.line(at(x,np.exp(-.5*((x-m.mu[Q])/sds[2,0])**2)/(sds[2,0]*np.sqrt(2*pi))),G,4)
        nb=int(200*e(.12,.72));counts,edges=np.histogram(sim[:nb,Q],np.arange(-2.25,4.26,.25))
        for j,k in enumerate(counts):
            x1,y1=at(edges[j],k/50);x2,y2=at(edges[j+1],0)
            s.c.drawRect(skc(x1+1,y1,x2-x1-2,y2-y1),paint(C,.5))
        tag(1110,153,f'{nb} of 200 draws added',C,24)
        foot('Bars accumulate in bins of width 0.25. The gold curve is the exact conditional density.',on(.24))
    elif i==23:
        k=2 if t<.337 or t>.698 else 0
        # Cross-fade two examples while the counts integrate all 200 outcomes.
        blend=1-gate(.31,.725)
        title('A connected path?',sz=49)
        row(290,'Gold ≥ 2 g/t',G,.1,34)
        row(363,'Four neighbours only',M,.19)
        count=int(200*e(.5,.684))
        if t<.5:row(455,f'Seed {m.seeds[k]}',W,.02,33,3)
        if count:
            row(454,f'{hits[:count].sum()} / {count} connected',C,.50,30,3)
            row(558,'55%',G,.665,76,2)
            row(628,'of these realizations',W,.69,28)
        cam(s,.17-.45*t,1.48-.68*e(.67,1),320,1050,470)
        for j,opacity in [(0,1-blend),(2,blend)]:
            g=gold[j];relief(s,g,h=1+6*e(.7,1),alpha=.39*opacity)
            relief(s,g,h=1+6*e(.7,1),mask=g>=2,alpha=opacity)
        z=2+gold[k]*(1+6*e(.7,1))
        if .5<t:
            for j in range(count):
                s.dot([80+(j%40)*12.2,765+(j//40)*12],4.3,C if hits[j] else D,on(.5))
            tag(313,746,'One dot per map  •  teal connects',M,20,on(.5))
        visited,path=routes[k];f=e(.07,.32) if t<.34 else (e(.34,.5) if t<.5 else 1)
        pts=s.p(xyz(z));pins(s,z)
        for v in visited[:int(len(visited)*f)]:s.dot(pts[v],6,G,blend if k==2 else 1-blend)
        if len(path):
            v=e(.19,.32)*blend if t<.34 else e(.704,.83)
            reveal(s,pts[path],v,INK,9);reveal(s,pts[path],v,W,4)
        if t<.5:
            row(545,'Connected' if k==2 else 'Separated',C if k==2 else R,size=36,alpha=gate(.27,.34) if k==2 else gate(.404,.5))
        
        foot('The uncertainty was in the space between the samples.',on(.80))
