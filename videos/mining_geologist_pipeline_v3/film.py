"""Beneath the collars. Time in seconds, distances in metres."""
from ink import *
import model as m, mine as n
from scipy.spatial.distance import cdist
DUR=[24,50,32,66,38,36,24,40,56,33,37,46]
START=np.r_[0,np.cumsum(DUR)]
CH=['The drill logs','Minimum curvature','The rock record','A field from contacts','Marching cubes','Equal lengths','Parent blocks','Spatial continuity','Ordinary block kriging','Swath checks','The economic limit','Bench by bench']
h=m.H;O=h.collar;A=np.array([0.,0.,-105]);J=np.array([0.,0.,-112]);COLL=n.COLL
CONTACT=np.array([r[2] for r in m.CONTACT])
GEO=[(m.HOLES[i].path(a,b,4),[T,D,R][m.LITH.index(l)],l) for i,a,b,l in m.GEO]
def intervals(rows):
    return [(m.HOLES[i].at([a,b]),grade(g)) for i,a,b,g in rows]
RAW=intervals(m.ASSAYS);CLIP=intervals(m.CLIPPED)
top=n.surface_quads(n.TOP);bot=n.surface_quads(n.BOT)
def grow(s,path,t,c,w=3,a=1):
    u=lim(t)*(len(path)-1);i=int(u)
    if i==len(path)-1:s.path(path,c,w,a)
    elif u>0:s.path(np.vstack([path[:i+1],mix(path[i],path[i+1],u-i)]),c,w,a)
def fly(s,keys,t,az):
    # Keys give target, field height, elevation and horizontal centre.
    for l,r in zip(keys,keys[1:]):
        if t<=r[0]:break
    k=ease((t-l[0])/(r[0]-l[0]))
    # Ease magnification in log space during macro shots.
    span=l[2]*(r[2]/l[2])**k
    p=(span-l[2])/(r[2]-l[2]) if l[2]!=r[2] else k
    s.camera(mix(l[1],r[1],p),span,az,mix(l[3],r[3],k),mix(l[4],r[4],k))
def mesh(s,a=1,count=None):
    if a<=.002:return
    nn=m.NORMALS[:count];light=-.50*s.rot[0]-.77*s.rot[1]+.4*s.eye
    d=(nn@light).clip(0,1)
    fres=(1-abs(nn@s.eye))**2
    col=rgb('145064')+d[:,None]*rgb('49ae92')+fres[:,None]*[62,75,98]+(d**22)[:,None]*[70,62,44]
    s.solid(m.TRI[:count],col,a,False)
def logs(s,a,frac=1,only=False):
    for q,c,l in GEO:
        if only and l!='Intrusion':continue
        grow(s,q,frac,c,9 if l=='Intrusion' else 5,a)
def trace(s,a):
    if a>.002:
        for hole in m.HOLES:s.path(hole.trace[::4],D,2.2,a)
def margin(s,a=1):
    if a<=.001:return
    s.c.drawRect(skc(0,0,669,900),sk.Paint(Shader=sk.GradientShader.MakeLinear([(0,0),(668,0)],[color(INK,a),color(INK,.97*a),color(INK,0)],[0,.72,1])))
def typeblock(s,head,rows,alpha=1,y=236):
    if alpha<=.001:return
    for i,line in enumerate(head.split('|')):
        s.txt(72,y+58*i,line,52,W,alpha,2,mw=522)
    y+=58*i+84
    for j,row in enumerate(rows):
        if isinstance(row,str):row=(row,M)
        txt,c,*rest=row
        f,size,b=(rest+[0,28,1][len(rest):])
        s.txt(74,y,txt,size,c,alpha*b,f,mw=489)
        y+=max(52,size+20)
def stage(s,k,t):
    az=.42+.021*(START[k]+t)
    def e(a,b):return ease((t-a)/(b-a))
    def gate(a,b,w=.72):return e(a,a+w)*(1-e(b-w,b))
    def txt(head,rows,alpha=1,y=236):typeblock(s,head,rows,alpha,y)
    def say(z,a=1,c=W):
        if a<=.002:return
        s.c.drawRect(skc(0,779,1600,121),sk.Paint(Shader=sk.GradientShader.MakeLinear([(0,780),(0,875)],[color(INK,0),color(INK,.96*a)])))
        s.txt(800,854,z,29,c,a,0,.5,1480)
    def camera(keys):fly(s,keys,t,az)
    if k==0:
        camera([(0,O,300,.92,1060),(16,O,286,.82,1035),(24,O,276,.78,1035)])
        s.grid(12,.34)
        for i,p in enumerate(COLL):
            u=e(6+.35*i,9+.35*i);q=s.p(p)
            start=np.array([386.,335.+(i%5)*54]);end=q[:2]
            at=mix(start,end,u)-[0,96*sin(pi*u)]
            if 0<u<1:
                s.line([mix(start,at,.74),at],C,1,.35)
                s.txt(*at,f'{p[0]:g}   {p[1]:g}   {p[2]:.1f}',19,C,sin(pi*u),3,.5)
            if u>0:s.dot(at,6 if i!=m.FOCUS else 10,G if i==m.FOCUS else C,u,True)
        margin(s)
        txt('Beneath|the collars',[('A synthetic gold deposit',G),('25 holes    /    240 m each',M)],1-e(4.7,5.6),289)
        if t<6:
            for j,(name,value) in enumerate([('COLLAR','DH13     0 E      0 N      12 Z'),('SURVEY','0 m      243.17°     −78.86°'),('LITHOLOGY','0 – 16 m      Cover'),('ASSAY','0 – 7 m       0.11 g/t Au')]):
                u=gate(.1+j*.58,5.95)
                s.txt(737,212+141*j,name,21,C,u,1);s.txt(737,257+141*j,value,31,W,u,3)
        b=gate(5,20)
        s.txt(72,220,'Collar coordinates',41,W,b,2)
        for j,z in enumerate(['Hole','East','North','Z (m)']):s.txt(75+119*j,282,z,22,C,b,1)
        page=min(4,max(0,int((t-6)/1.75)))
        for i,p in enumerate(COLL[5*page:5*page+5]):
            for j,z in enumerate([m.NAMES[5*page+i],*['%.1f'%f for f in p]]):
                s.txt(75+119*j,335+i*54,z,23,G if i+5*page==12 else W,b,3)
        txt('Where does|DH13 go?',[('East 0    North 0    Z +12 m',G),'The collar fixes the start.','A survey gives direction.'],e(19.7,21))
        say('Four tables share a hole ID.',gate(0,5.6));say('Each row fixes one starting point in space.',gate(5.5,19.5))
    elif k==1:
        origin=O-[0,0,10];depth=45*e(21,27)+195*e(28,38)
        tip=h.at(depth);focus=mix(origin,tip,e(21,25))
        camera([(0,O,276,.78,1035),(4,origin,98,.65,1035),(12,origin,98,.25,1035),(21,origin,98,.28,1035),(26,focus,119,.28,1035),(38,focus,119,.32,1035),(41,A,407,.34,1035),(50,A,407,.34,1035)])
        a=1-e(1,4)+e(38,41);s.grid(12,.3*a);s.dots(COLL,5,C,a);s.dot(s.p(O),9,G,1,True)
        if t<24:
            b=gate(2,13);sw=np.deg2rad(h.az[0])*e(3,7)
            ar=np.linspace(0,sw,100);u=np.array([sin(sw),cos(sw),0])
            s.path(O+ring(30),D,1.6,b);s.arrow(O,O+[0,32,0],M,b,2)
            s.txt(*(s.p(O+[0,35,0])[:2]+[-10,0]),'N',23,W,b,1)
            s.path(O+np.c_[sin(ar),cos(ar),0*ar]*26,G,4,b)
            s.arrow(O,O+u*30,G,b,3)
            dip=np.deg2rad(h.dip[0])*e(7,11);da=np.linspace(0,dip,65)
            s.path(O+20*(cos(da)[:,None]*u+np.c_[0*da,0*da,sin(da)]),C,4,b)
            s.arrow(O,O+32*(u*cos(dip)+[0,0,sin(dip)]),C,gate(6,23),5)
            s.arrow(O,O+h.u[1]*32,G,gate(11,23),4)
            # Show the tiny angle on a calibrated inset with both rays hinged at O.
            b=gate(12,20)
            if b:
                base=s.p(O)[:2]+[143,128];an=np.linspace(0,h.beta[0]*10,52)
                s.line([base,base+[0,225]],C,3,b);s.line([base,base+225*np.array([sin(an[-1]),cos(an[-1])])],G,3,b)
                s.line(base+150*np.c_[sin(an),cos(an)],W,2,b)
                s.txt(*(base-[0,15]),'β   ×10 angular view',21,W,b,0)
        if depth>0:
            s.path(h.at(np.linspace(0,depth,200)),C,4)
            s.dots(h.xyz[m.MD<=depth],6,G)
            s.dot(s.p(tip),8,W,1,True)
            idx=min(4,np.searchsorted(m.MD,depth,side='right')-1)
            s.arrow(tip,tip+15*(h.at(min(240,depth+.01))-h.at(max(0,depth-.01)))/(.01 if depth>=240 else .02),G,gate(21,38),3)
        order=[x for x in m.HOLES if x!=h]
        for j,x in enumerate(order):grow(s,x.trace,(t-41)*3-j,C,2.7)
        margin(s)
        txt('A bearing,|then a dip',[('Azimuth   %06.2f°'%np.rad2deg(sw if t<24 else 0),G,3,27,e(2,3)),('Clockwise from north',M),('Dip       %+.2f°'%np.rad2deg(dip if t<24 else 0),C,3,27,e(6,7)),('Down is negative.',M,0,26,e(7,8))],gate(-1,12))
        txt('How far does|the tangent turn?',[('0 m     243.17°   −78.86°',C,3,25),('45 m    254.96°   −81.15°',G,3,25),('β = arccos (u₀ · u₁)',W,2,32,e(13,14)),(f'β = {np.degrees(h.beta[0]):.3f}°',G,2,36,e(14,15)),('RF = 2 tan(β / 2) / β',W,2,30,e(16,17)),(f'     = {h.rf[0]:.6f}',C,3,29,e(17,18))],gate(12,21),202)
        txt('From direction|to distance',[('Δr = ½ ΔMD RF (u₀ + u₁)',W,2,30),('First 45 m along the arc',M),*[(f'Δ{l}     {v:+.3f} m',c,3,29,e(21+i,22+i)) for i,(l,v,c) in enumerate(zip('ENZ',h.delta[0],[C,G,P]))]],gate(21,28))
        txt('Follow the tip',[(f'DH13     {depth:6.1f} m',C,3,30),*[(f'{l}   {v:+8.2f} m',W,3,28) for l,v in zip('ENZ',tip)]],gate(28,40))
        txt('Repeat the arc',[('6 stations per hole',C),'The next arc starts with','the last tangent.',(f'{1+min(24,int(max(0,t-41)*3))} of 25 complete',G)],e(40,41))
        say('The two surveys give directions. The second position is still unknown.',gate(11,18))
        say('As the tangent turns uniformly, its integral traces a circular arc.',gate(18,28))
        say('Measured depth follows the curve. Elevation measures only the vertical change.',gate(28,39))
    elif k==2:
        camera([(0,A,407,.34,1035),(8,A,432,.39,1035),(16,np.array([0.,0.,-31]),395,.23,1035),(22,A,510,.32,1035),(32,J,295,.32,1035)])
        trace(s,1-e(1,6)+.24*gate(6,32))
        logs(s,1-e(8,12),e(0,6));logs(s,e(25,29),1,True)
        b=gate(5,19)
        s.solid(top[top[:,0,0]<-155+313*e(5,10)],C,.65*b)
        s.dots(COLL,5,G,b);s.dots(n.COVER_CONTACT[:int(25*e(9,13))],6,W,gate(9,22))
        s.solid(bot[bot[:,0,0]<-155+313*e(13,18)],T,.88*gate(13,20))
        a=gate(17,28,2);lift=43*gate(19,26,3)
        s.solid(n.HOST,D,.83*a);s.solid(n.COVER+[0,0,lift],T,a)
        s.dots(CONTACT,7,W,e(28,31));margin(s)
        txt('Paint the logs',[('DH13   /   measured depth',M),*[(f'{a:5.1f} – {b:5.1f}   {l}',[T,M,R][m.LITH.index(l)],3,24,e(j,j+1)) for j,(_,a,b,l) in enumerate([r for r in m.GEO if r[0]==12])]],gate(-1,7))
        txt('Two horizons',[('Topography',C,1,29),'Pass through all 25 collars.',('Base of cover',T,1,29,e(9,10)),('Pick each logged boundary.',W,0,25,e(10,11)),('Fit elevation from X and Y.',W,0,25,e(13,14))],gate(7,18.5))
        txt('Split the rock',[('Cover',T,1,32),('Host before intrusion',M,1,29),'The two closed solids','share one boundary.'],gate(18.5,26))
        txt('Inside the host',[('10 holes cut the intrusion.',R),('20 changes of rock type',W,0,26,e(28,29)),('pin down its boundary.',W,0,26,e(28,29))],e(26,27))
        say('The cover ends at 16 m down each hole. Its elevation varies with dip and terrain.',gate(9,17.8))
        say('Exploded view   /   the gap is for visibility only.',gate(19,26))
    elif k==3:field_scene(s,t,az,e,gate,txt,say)
    elif k==4:cube_scene(s,t,az,e,gate,txt,say)
    elif k in [5,6]:supports(s,k,t,az,e,gate,txt,say)
    elif k==7:variogram(s,t,az,e,gate,txt,say)
    elif k==8:ordinary(s,t,az,e,gate,txt,say)
    elif k==9:swaths(s,t,az,e,gate,txt,say)
    else:pit(s,k,t,az,e,gate,txt,say)
    a=gate(0,DUR[k],.8)
    s.txt(74,77,f'{k+1:02d}',23,G,a,3);s.line([[124,69],[171,69]],D,2,a);s.txt(193,77,CH[k].upper(),21,C,a,1)
GP=m.GRID.reshape(-1,3);FV=m.F.ravel();NODE=np.argmin(np.linalg.norm(GP-m.Q,axis=1));Q=GP[NODE]
PHI=m.kernel(Q,m.P,m.L).ravel();TERMS=PHI*m.W;ACC=np.r_[-1,-1+np.cumsum(TERMS)]
# A real three-crossing cell towards the visible face. Choose a well-spaced projection.
def choose():
    best=-1
    for i in m.ACTIVE[m.COUNTS[m.ACTIVE]==1]:
        idx=m.CUBE+np.unravel_index(i,m.NGRID)
        pp=m.GRID[tuple(idx.T)];ff=m.F[tuple(idx.T)]
        crossings=[(a,b) for a,b in m.EDGES if ff[a]*ff[b]<0]
        if len(crossings)!=3:continue
        mid=pp.mean(0)
        score=min(abs(ff))-.0004*np.linalg.norm(mid-J)
        if score>best:
            best=score;pick=(i,pp,ff,mid,crossings)
    return pick
ID,PP,FF,MID,CE=choose()
CROSS=np.array([PP[a]-FF[a]/(FF[b]-FF[a])*(PP[b]-PP[a]) for a,b in CE])
assert cdist(CROSS,m.TRI[m.PREFIX[ID]]).min(1).max()<.0001
ORDER=np.argsort(np.linalg.norm(m.TRI.mean(1)-MID,axis=1));ORDER=np.r_[m.PREFIX[ID],ORDER[ORDER!=m.PREFIX[ID]]]
def lattice(s,q,a):
    if a<.003:return
    ix=np.arange(q)
    # Current sheet at full density. Thin distant, already evaluated background.
    use=(ix>q-1369)|(FV[:q]>-.09)|(ix%31==0)
    ix=ix[use];bins=np.clip(((FV[ix]+1)*10).astype(int),0,20)
    for b in np.unique(bins):
        ids=ix[bins==b];r=b/10-1
        s.dots(GP[ids],2.5 if b>=9 else 1.35,signed(r),a*(.91 if b>=9 else .32))
def field_scene(s,t,az,e,gate,txt,say):
    site=m.P[0]
    fly(s,[(0,J,295,.32,1035),(8,J,442,.4,1035),(13,site,500,.24,1035),(24,site,500,.5,1035),(31,site,473,.5,1035),(36,J,414,.3,1035),(54,J,414,.35,1035),(66,J,414,.38,1035)],t,az)
    logs(s,1-e(0,6),1,True);s.dots(CONTACT,7,W,1-e(5,10))
    a=1-e(8,12)+gate(30,58,3)
    u=int(e(1,8)*len(m.P));s.dots(m.P[:u],3.6,signed(m.D[:u]),a)
    if 8<t<34:
        b=gate(8,34,2);s.dot(s.p(site),7,G,b,True)
        range_=90+90*e(14,19)
        radius=np.linspace(0,196,100);weight=m.spheroidal(radius,range_)
        # A diameter profile is revolved into a radial height graph.
        angle=np.linspace(0,2*pi*e(19,24),55)[:,None]+az
        g=site+np.stack([radius*cos(angle),radius*sin(angle),weight*128+angle*0],-1)
        if t>19:
            q=quads(g);s.solid(q,ramp(q.mean(1)[:,2]-site[2],0,128,np.array([rgb('284e86'),C,G])),gate(19,27),False)
            for r in g[::4]:s.path(r,W,1,.48*gate(19,27))
            for r in g.transpose(1,0,2)[::10]:s.path(r,W,1,.4*gate(19,27))
        b=gate(9,26)
        grow(s,g[0],e(10,14),C,4,b)
        s.path([site,site+[0,0,128]],M,2,b);s.path([site,site+196*np.array([cos(az),sin(az),0])],M,2,b)
        r=range_;p=site+r*np.array([cos(az),sin(az),0])
        s.dot(s.p(p+[0,0,128*m.spheroidal(r,r)]),6,G,b,True)
        s.txt(*(s.p(p)[:2]+[-20,37]),'R',26,G,b,2)
        s.txt(*(s.p(site+[0,0,128])[:2]+[-40,0]),'1',24,W,b)
        for j,r in enumerate([45.,90.,135.,180.]):
            b=gate(24.8+j*.7,33)
            for alpha in np.arange(0,pi,pi/10):
                q=ring(r);s.path(site+np.c_[q[:,0]*cos(alpha),q[:,0]*sin(alpha),q[:,1]],C,1,.32*b)
            s.path(site+ring(r),G,2,b)
            s.txt(*(s.p(site+[r*cos(az),r*sin(az),0])[:2]+[-22,28]),f'{m.spheroidal(r,m.L):.3f}',18,G,b,3)
    if 33<t<56:
        # Actual matrix rows from inter-site distances.
        b=gate(33,43)
        for j in range(4):
            for i in range(j):
                s.path(m.P[[i,j]],G,2,b*e(33+j,34+j))
            s.dot(s.p(m.P[j]),7,G,b,True)
        if t>=42:
            b=gate(42,56)
            pos=3*e(42,49)+(len(m.W)-3)*e(49,54)
            count=int(pos);i=min(count,len(m.W)-1)
            for j in range(max(0,i-22),i+1):
                c=G if TERMS[j]>=0 else B
                s.path([m.P[j],Q],c,1.6,.46*b)
            grow(s,[m.P[i],Q],pos-count,G,4,b)
            s.dot(s.p(Q),10,W,b,True);s.dot(s.p(m.P[i]),7,G,b,True)
            # Trace the running total, including cancellations.
            vals=ACC[:count+1];lo=ACC.min();hi=ACC.max()
            s.line(np.c_[654+np.arange(count+1)*2.2,750-97*(vals-lo)/(hi-lo)],C,2.3,b)
    if t>=54:
        q=int(len(GP)*e(54,65));lattice(s,q,e(54,55))
        if q:s.dot(s.p(GP[q-1]),6,G,1-e(64,65),True)
    margin(s)
    txt('Which side?',[('0     logged contact',W,3,25),('+     inside',R,3,25,e(1,2)),('−     outside',B,3,25,e(2,3)),('Negative boundary anchors',M,0,25,e(5,6)),('help close the surface.',M,0,25,e(5,6))],gate(-1,9))
    if 8<t<34:
        txt('One radial basis',[('Order 3 spheroidal kernel',C),('x = 2.680 r / R',W,2,31),('Linear to x = ½',M,0,26,e(11,12)),(f'Then (1 + x²)⁻¹·⁵ / {m.C0:.3f}',M,2,25,e(12,13)),(f'R = {range_:.0f} m',G,2,38,e(13,14)),(f'φ(R) = {m.REFERENCE:.3f}',G,2,28,e(14,15))],gate(9,33))
    if 32<t<43:
        b=gate(33,43)
        txt('Solve the weights',[('Kᵢⱼ = φ(‖pᵢ − pⱼ‖)',G,2,29),('First 4 of 375 sites',M,0,24)],b,183)
        for j in range(4):
            for i in range(4):
                s.txt(76+i*101,377+j*40,f'{m.K[j,i]:.3f}',23,C if i==j else W,b*e(33+.78*j,34+.78*j),3)
        s.txt(74,572,'(K + 10⁻⁵ I) w = d + 1',30,W,b*e(36,37),2)
        s.txt(74,632,f'w₁ = {m.W[0]:+.4f}     w₂ = {m.W[1]:+.4f}',24,G,b*e(38,39),3)
        s.txt(74,691,f'Maximum residual   {m.RES:.5f}',23,M,b*e(39,40))
    if 42<t<56:
        txt('One grid node',[('f(q) = −1 + Σ wᵢ φᵢ',W,2,32),('q = (%g, %g, %.1f) m'%tuple(Q),M,3,22),(f'{count} of {len(m.W)} terms added',C,0,26),(f'w     {m.W[i]:+.5f}',G,3,27),(f'φ      {PHI[i]:.5f}',W,3,27),(f'wφ    {TERMS[i]:+.5f}',G,3,27),(f'f     {ACC[count]:+.5f}',C,3,30)],gate(43,56),166)
    if t>=55:txt('Fill the grid',[(f'{q:,} / {len(GP):,}',C,1,32),'nodes evaluated',('f < 0      host',B,3,25),('f = 0      contact',W,3,25),('f > 0      intrusion',R,3,25)],e(56,57))
    say('The signs come from the logs. The strength of each offset is a modelling choice.',gate(0,9))
    say('Influence falls with distance. A longer range spreads the same peak farther.',gate(9,19))
    say('Rotate the profile. Height now measures influence over a plane.',gate(19,25))
    say('In space, points at the same radius have equal influence.',gate(25,33))
    say('Each row asks the weighted kernels to reproduce one signed target d.',gate(33,43))
    say('Add each product to a background of −1. Opposite signs can cancel.',gate(43,56))
    say('Between warm and cool nodes lies a surface where the sum is zero.',gate(56,66))
def cube_scene(s,t,az,e,gate,txt,say):
    # Hold an oblique angle while labels are on screen.
    az=mix(az, .58+pi+.004*(t-13),gate(0,29,5))
    fly(s,[(0,J,414,.38,1035),(5,MID,20,.48,1035),(21,MID,20,.48,1035),(28,J,229,.42,1035),(32,J,213,.38,1035),(38,J,207,.31,875)],t,az)
    lattice(s,len(GP),1-e(.5,3.7))
    b=gate(0,27,2)
    s.box(MID,m.SPACING,M,b,2.5)
    for j,(p,f) in enumerate(zip(PP,FF)):
        q=s.p(p);s.dot(q,8,R if f>0 else B,b,True)
        bb=gate(4.3+j*.22,21)
        yy=q[1]+(-20 if j>3 else 36)
        s.txt(q[0],yy,f'{f:+.3f}',23,R if f>0 else B,bb,3,.5)
        if j in CE[0]:s.txt(q[0]+(55 if j==CE[0][0] else -55),yy,'A' if j==CE[0][0] else 'B',22,W,gate(8,17),1,.5)
    for j,(a,d) in enumerate(CE):
        c=gate(7,23)
        s.path(PP[[a,d]],G,4,c*(1 if j==0 else .56))
        s.dot(s.p(mix(PP[a],CROSS[j],e(10+j*2,13+j*2))),9,W,gate(10+j*2,26),True)
    if t>=16:
        r=e(16,20);tr=CROSS.copy();tr[2]=mix(CROSS[0],CROSS[2],r)
        s.solid(tr[None],C,.8*(1-e(23,26)),False);s.path(tr[[0,1,2,0]],W,3,gate(16,26))
    if t>=20:
        count=1+int((len(ORDER)-1)*e(22,33));ids=ORDER[:count]
        nn=m.NORMALS[ids];d=(nn@(-.50*s.rot[0]-.77*s.rot[1]+.4*s.eye)).clip(0,1)
        col=rgb('145064')+d[:,None]*rgb('49ae92')+(1-abs(nn@s.eye))[:,None]**2*[62,75,98]+(d**22)[:,None]*[70,62,44]
        if count<len(ORDER):col[-35:]=mix(col[-35:],G,gate(23,33))
        s.solid(m.TRI[ids],col,e(20,22),False)

    margin(s,1-e(31,35))
    a,d=CE[0];fa,fb=FF[a],FF[d];u=-fa/(fb-fa)
    txt('Eight corners',[('One sign differs.',G),('Three edges cross zero.',W,0,27,e(6,7))],gate(-1,9))
    txt('Find zero',[('a    %+.4f'%fa,signed(np.sign(fa)),3,28),('b    %+.4f'%fb,signed(np.sign(fb)),3,28),('t = −a / (b − a)',W,2,33,e(9,10)),(f't = {u:.4f}',G,2,36,e(10,11)),('p = A + t (B − A)',C,2,32,e(11,12))],gate(9,16.6))
    txt('Join the cuts',[('3 crossings',G,1,32),('1 triangle',C,1,32,e(17,18))],gate(16.6,23))
    if t>=22:txt('Grow the surface',[(f'{count:,} triangles',C,1,31),'Repeat in every cell','that straddles zero.'],gate(23,33))
    say('Read the signed field at each corner of this cell.',gate(1,8.8))
    say('Linear interpolation gives the fraction of the edge from A to B.',gate(9,16.6))
    say('The cuts become vertices shared with adjacent cells.',gate(16.6,24))
    say(f'One watertight surface     /     {m.MESH.volume:,.0f} m³',gate(32,38))
I,LO,HI=m.DEMO_RUN
PARTS=[(max(a,LO),min(b,LO+5),g) for i,a,b,g in m.CLIPPED if i==I and min(b,LO+5)>max(a,LO)]
MEAN=sum((b-a)*g for a,b,g in PARTS)/5
assert len(PARTS)==3 and np.isclose(MEAN,next(g for i,a,b,g,p in m.COMP if i==I))
ECLR=grade(m.EG);BCLR=grade(m.BGR);VCLR=var(m.BVAR)
def supports(s,k,t,az,e,gate,txt,say):
    if k==5:
        mid=h.at(LO+2.5)
        fly(s,[(0,J,207,.31,875),(5,J,359,.35,1035),(9,J,254,.29,1035),(12,mid,8.3,.16,1035),(24,mid,8.3,.16,1035),(28,J,223,.34,1035),(36,J,220,.38,1035)],t,az)
        mesh(s,1-.83*e(0,4)-.17*e(9,11)+.17*e(26,28))
        a=gate(.5,9.5,2)
        if a:
            for q,c in RAW[:int(len(RAW)*e(1,5))]:s.path(q,c,4,a)
        a=gate(4,12.55)+gate(23.7,32)
        if a:
            for q,c in CLIP:s.path(q,c,9,a)
        margin(s,e(0,3))
        u=gate(11.85,24.3,.55)
        if 10<t<26:
            for j,(x,y,g) in enumerate(PARTS):
                q=s.p(h.at([x,y]))[:,:2];col=grade(g);p=q.mean(0)
                s.line(q,col,41,u)
                s.line([q[0]-[29,0],q[0]+[29,0]],W,1.8,u)
                s.txt(*(p+[54,8]),f'{y-x:.3f} m',24,W,u,3)
                v=e(13+j*2,14.5+j*2)
                dest=np.array([74,392+58*j]);loc=mix(p-[270,0],dest,v)
                s.txt(*loc,f'{y-x:.3f} × {g:.3f}',29,mix(col,W,.35),max(u,gate(21,26)*v),3)
                s.txt(362,392+58*j,f'= {(y-x)*g:.3f}',25,W,v*max(u,gate(21,26)),3)
            s.line([q[1]-[29,0],q[1]+[29,0]],W,1.8,u)
            for d in [LO,LO+5]:
                xy=s.p(h.at(d));s.txt(xy[0],xy[1]+(-22 if d==LO else 38),f'{d:.3f} m',22,M,u,3,.5)
            p=s.p(mid)[:2];s.line([p+[205,-264],p+[205,264]],grade(MEAN),27,e(20,22)*u)
            s.txt(*(p+[232,10]),f'{MEAN:.3f} g/t',26,G,e(20,22)*u,3)
        for j,(i,x,y,g,p) in enumerate(m.COMP):
            b=e(27,29)*(1 if m.GOOD[j] else 1-e(29,31))
            if b:
                r=e(29+3*j/len(m.COMP),32+3*j/len(m.COMP))
                s.path(mix(m.HOLES[i].at([x,y]),p,r),grade(g),10,b)
                s.dot(s.p(p),6*r,grade(g),b)
        txt('Which lengths|count?',[(f'{len(RAW):,} assay intervals',W),('Split at the mesh.',C,0,29,e(3,4)),(f'{len(CLIP)} pieces inside',G,1,28,e(5,6))],gate(.5,10))
        txt('First five metres',[('DH13    /    gold in g/t',M),('length × grade',C,0,24)],gate(10,26),185)
        s.line([[74,544],[518,544]],W,2,gate(18,26))
        s.txt(74,595,f'{MEAN*5:.3f}  /  5.000',32,W,gate(18,26),3)
        s.txt(74,670,f'{MEAN:.3f} g/t',46,G,gate(20,26),2)
        txt('One point per|full composite',[(f'{len(m.EG)} equal supports',C,1,28),('10 short tails set aside',M,0,25,e(29,30))],e(26,27))
        say('The estimated surface meets DH13 at a different depth from the logged contact.',gate(6,12))
        say('A longer intersection carries proportionally more weight.',gate(12,26))
        say('Use the position halfway along each 5 m interval.',gate(27,36))
        s.legend('Gold  /  g/t',a=gate(1,10)+e(27,28))
    else:
        s.camera(J,220+59*e(0,6)-40*e(15,23),az,.38+.14*sin(t*pi/24))
        mesh(s,.17+.17*gate(11,24))
        s.dots(m.EP,6,ECLR,1-e(0,5)+e(20,24))
        ix=np.arange(int(len(m.CAND)*e(1,7)));q=m.CAND[ix]
        b=1-e(9,15);s.dots(q,2.3,D,b)
        if len(ix) and t<10:
            for p in q[-min(len(ix),60):]:s.box(p,14,D,.29*b,.9)
        nshow=int(e(6,17)*len(m.BC));s.dots(m.BC[:nshow],4,G,1-e(15,19))
        count=int(len(m.BC)*e(11,19));s.blocks(m.BC[:count],C,.88*(1-e(20,24)))
        margin(s)
        txt('A grid of cubes',[('14 × 14 × 14 m',C,1,30),(f'{len(ix):,} candidate centres',M),'Keep the centre if it','falls inside the mesh.'],gate(-1,11))
        txt('Keep whole blocks',[(f'{nshow} parents',G,1,32),('Each counts as 2,744 m³.',W),('Mesh     %9.0f m³'%m.MESH.volume,M,3,24,e(16,17)),('Blocks   %9.0f m³'%(len(m.BC)*14**3),C,3,24,e(17,18))],e(11,12))
        say('A boundary block can extend into host rock. Subblocking would split it into smaller cells.',gate(9,24))
def axes(s,x,y,w,height,hi,yticks,xname,xticks,xmax):
    for j in yticks:
        yy=y-height*j/hi;s.line([[x,yy],[x+w,yy]],D,1,.55)
        s.txt(x-16,yy+7,f'{j:g}',20,M,1,3,1)
    for j in xticks:s.txt(x+w*j/xmax,y+32,str(j),20,M,1,3,.5)
    s.txt(x+w*.5,y+76,xname,23,M,1,0,.5)
    return lambda u,v:np.stack(np.broadcast_arrays(x+w*np.asarray(u)/xmax,y-height*np.asarray(v)/hi),-1)
def variogram(s,t,az,e,gate,txt,say):
    s.camera(J,239+28*e(0,3),az,.38,1035-20*e(0,3))
    mesh(s,.17*(1-e(0,4)));s.dots(m.EP,6,ECLR,1-.6*gate(3,38,3))
    b=gate(1,15)
    if b:
        j=0 if t<7.6 else 3
        ids=np.flatnonzero(m.BINS==j);l=ids[np.argmin(abs(m.DIFF[ids]-m.EXP[j]))]
        i1,i2=m.PA[l],m.PB[l];p=m.EP[[i1,i2]]
        u=gate(1,7.6) if j==0 else gate(7.6,15)
        grow(s,p,e(1+6.6*bool(j),3+6.6*bool(j)),G,4,u)
        for ii,pp in enumerate(s.p(p)):
            s.dot(pp,8,W,u,True)
            s.txt(pp[0]+(-22 if ii else 22),pp[1]+5,f'{m.EG[[i1,i2][ii]]:.3f}',23,G,u,3,1 if ii else 0)
        margin(s)
        txt('A pair of samples',[(f'h = {m.DIST[l]:.2f} m',C,2,34),('½ (g₁ − g₂)²',W,2,37),('½ (%.3f − %.3f)²'%(m.EG[i1],m.EG[i2]),G,3,26,e(3,4)),(f'= {m.DIFF[l]:.4f} (g/t)²',G,3,26,e(4,5)),(f'Bin   {12*j} to {12*j+12} m',M,0,25,e(5,6))],u)
    if 14<t<29:
        r=e(15,27)*10;j=min(9,int(r));ix=np.flatnonzero(m.BINS==j)
        L=int((r-j)*len(ix));sel=ix[max(0,L-10):L]
        s.lines(s.p(m.EP[np.stack([m.PA[sel],m.PB[sel]],1)]),G,1.9,gate(14,29))
    if t>15:
        margin(s);s.c.save();s.c.saveLayerAlpha(None,int(255*e(15,16)*(1-e(39,40))))
        s.txt(75,179,'Semivariance',39,W,1,2);s.txt(75,224,'Average ½ (g₁ − g₂)²    /    (g/t)²',23,M)
        pxy=axes(s,133,569,418,260,.2,[0,.05,.1,.15,.2],'Separation  /  m',[0,30,60,90,120],120)
        count=min(10,int(e(15,27)*10))
        if count<10:
            s.line([pxy(count*12,0),pxy(count*12,.2),pxy(count*12+12,.2),pxy(count*12+12,0)],C,1,.18,True)
            for z in ix[:L:3]:
                if m.DIFF[z]<.2:s.dot(pxy(m.DIST[z],m.DIFF[z]),2,G,.7)
            s.txt(80,726,f'{L:,} pairs in this 12 m bin',24,C)
        for i in range(count):s.dot(pxy(m.LAG[i],m.EXP[i]),6,G,1,True)
        r=e(27,34)*120;v=np.linspace(.00001,max(.00002,r),101)
        s.line(pxy(v,m.gamma(v,m.VP)),C,3.6,e(27,28))
        nug,part,ran=m.VP
        s.line([pxy(ran,0),pxy(ran,nug+part),pxy(120,nug+part)],W,1.6,e(31,32))
        s.txt(80,273,'γ = c₀ + c (1.5u − 0.5u³)     u = min(h/R, 1)',20,C,e(27,28),2,mw=492)
        s.txt(80,701,f'Nugget ≈ 0     Sill {part+nug:.3f} (g/t)²',24,W,e(28,30))
        s.txt(80,747,f'Spherical range   {ran:.1f} m',27,C,e(30,32))
        s.c.restore()
        radius=min(ran,r);b=gate(27,40,2);centre=m.EP[np.argmin(np.linalg.norm(m.EP-J,axis=1))]
        for ang in np.arange(0,pi,pi/8):
            q=ring(radius);s.path(centre+np.c_[q[:,0]*cos(ang),q[:,0]*sin(ang),q[:,1]],C,1.5,.48*b)
        s.path(centre+ring(radius),C,3,b)
        s.dots(m.EP[np.linalg.norm(m.EP-centre,axis=1)<radius],6,G,b)
    say('Nearby samples often have similar grades. Compare their squared difference.',gate(0,7.6))
    say('A more distant pair enters a different bin.',gate(7.6,14))
    say('Each gold point averages one bin. Its position is the mean pair distance.',gate(15,27))
    say('Fit a spherical curve, giving more weight to bins with more pairs.',gate(27,33))
    say('At the range, the curve reaches its sill. The model assigns no covariance beyond it.',gate(33,40))
ix,mat,rhs,sol=m.SYSTEMS[m.TARGET]
NEAR=m.EP[ix];SUP=m.Q+m.OFF;WEIGHTS=sol[:-1];RUNNING=np.r_[0,np.cumsum(WEIGHTS*m.EG[ix])]
BCORDER=np.argsort(np.linalg.norm(m.BC-m.Q,axis=1))
def ordinary(s,t,az,e,gate,txt,say):
    fly(s,[(0,J,267,.38,1015),(5,m.Q,38,.4,1035),(10,m.Q,38,.44,1035),(14,m.Q,115,.38,1035),(38,m.Q,115,.43,1035),(44,J,238,.39,1035),(56,J,235,.46,1035)],t,az)
    s.dots(m.EP,6,ECLR,1-e(0,5)+.14*gate(12,40))
    if t<44:
        b=1-e(38,44)
        s.box(m.Q,14,W,b,2.6)
        s.dots(SUP[:int(e(4,8)*8)],8,C,gate(4,39))
        count=int(12*e(10,15));s.dots(NEAR[:count],8,ECLR[ix[:count]],b)
        for j,p in enumerate(NEAR[:count]):s.path([p,m.Q],M,1.6,b*.54)
        a=gate(14,20);s.path(NEAR[:2],G,4,a)
        for j in range(2):s.dot(s.p(NEAR[j]),9,G,a,True)
        for j,p in enumerate(SUP):
            s.path([NEAR[0],p],C,2.2,gate(19+j*.26,25))
        s.dot(s.p(NEAR[0]),9,W,gate(19,25),True)
        u=12*e(28,38);l=int(u)
        for j,p in enumerate(NEAR):
            a=gate(24+.25*j,41)
            s.path([p,m.Q],G,1+30*abs(WEIGHTS[j]),a*.86)
            if j==l:s.dot(s.p(mix(p,m.Q,u-j)),9,W,a,True)
        s.blocks([m.Q],BCLR[m.TARGET],e(36,39),13.56)
    if t>=40:
        count=1+int((len(m.BC)-1)*e(40,47));ids=BCORDER[:count]
        b=e(48,51)*(1-e(54,56));s.blocks(m.BC[ids],mix(BCLR[ids],VCLR[ids],b))
    margin(s)
    txt('Estimate a volume',[('One 14 m parent',G),'A centre is just one point.',('Average over eight points',C,0,26,e(4,5)),('at ±3.5 m on each axis.',C,0,26,e(5,6))],gate(-1,10))
    txt('Choose neighbours',[('12 nearest composites',G),'At most three per hole.',('5 m supports represented',M),('by their midpoints.',M)],gate(10,15))
    distance=np.linalg.norm(NEAR[0]-NEAR[1])
    txt('Sample to sample',[('Γᵢⱼ = γ(‖pᵢ − pⱼ‖)',G,2,32),(f'h₁₂ = {distance:.3f} m',W,3,26),('Γ₁₂ = %.5f'%mat[0,1],C,3,28,e(16,17)),('First 3 × 3 entries',M,0,24,e(16,17)),*[(('  '.join(f'{v:.4f}' for v in row[:3])),W,3,25,e(16+j*.45,17+j*.45)) for j,row in enumerate(mat[:3])]],gate(15,20),168)
    ds=np.linalg.norm(SUP-NEAR[0],axis=1)
    txt('Sample to block',[('b₁ = ⅛ Σ γ(h₁ₖ)',C,2,32),*[(f'{d:5.2f} m    →    {m.gamma(d,m.VP):.5f}',M,3,22,e(19.7+j*.24,20.4+j*.24)) for j,d in enumerate(ds[:4])],('… and four more',M,0,23,e(21,22)),(f'b₁ = {rhs[0]:.5f}',C,2,32,e(22,23))],gate(20,25),170)
    txt('Solve for weights',[('Γw + μ1 = b',W,2,35),('Σ wᵢ = 1',G,2,37,e(25,26)),('A constant grade must',M),('stay constant.',M),(f'μ = {sol[-1]:+.5f}',C,3,27,e(26,27))],gate(25,29))
    if 28<t<41:
        b=gate(29,41);s.txt(75,159,'Weight × grade',41,W,b,2)
        for j,(w,g) in enumerate(zip(WEIGHTS,m.EG[ix])):
            y=222+36*j;a=b*(.22+.78*lim(u-j+.5))
            s.txt(76,y,f'{w:.4f}',23,G,a,3)
            s.txt(178,y,f'×  {g:.3f}',23,W,a,3)
            s.line([[320,y-7],[320+w*g*570,y-7]],grade(g),9,a)
        s.txt(76,714,f'Σ w = {WEIGHTS[:l].sum():.4f}',25,M,b,3)
        s.txt(76,771,f'{RUNNING[l]:.3f} g/t',39,C,b,2)
    if t>=40:
        txt('Estimate each block',[(f'{count} of 302',G,1,32),('Same neighbourhood rules.',M),('New distances and weights.',M)],gate(41,49))
        txt('Kriging variance',[('σ² = wᵀ b + μ − γ(B,B)',P,2,30),('Subtract the mean within-',M),('block semivariance.',M),(f'γ(B,B) = {m.selfgamma:.5f}',W,3,25),(f'First block    {m.BVAR[m.TARGET]:.5f}',P,3,24)],gate(49,55))
        s.legend('Gold  /  g/t',a=gate(41,49)+e(54.8,56))
        s.legend('Variance  /  (g/t)²',var,.14,gate(49,55))
    say('Eight equal volumes give eight equally weighted support points.',gate(2,10))
    say('Use the fitted variogram to convert every separation to semivariance.',gate(14,20))
    say('One right-hand side entry averages the eight sample-to-support values.',gate(20,25))
    say('The last equation forces all twelve weights to sum to one.',gate(25,29))
    say('Multiply each grade by its solved weight and add the contributions.',gate(29,41))
    say('Lighter pink means greater modelled uncertainty. It says nothing about the grade itself.',gate(49,55))
def swaths(s,t,az,e,gate,txt,say):
    j=min(2,int(t/11));u=(t-11*j)/11;axis='XYZ'[j];rows=n.SWATH[j]
    s.camera(J,235+35*sin(pi*t/33),az,.46+.16*sin(t/33*pi))
    s.blocks(m.BC,BCLR,1-.8*gate(0,33,1))
    s.dots(m.EP,4,G,.44*gate(0,33))
    f=12*lim((u-.04)/.86);i=min(11,int(f));r=rows[i];a=gate(j*11,j*11+11,.55)
    step=rows[1,0]-rows[0,0];q=rows[0,0]+(f-.5)*step
    c=J.copy();c[j]=r[0];extent=np.array([174.,144.,114.]);extent[j]=step
    s.box(c,extent,C,.7*a,1.7)
    sq=c+cube[faces[[3,4,1][j]]]*extent;sq[:,j]=q
    s.solid(sq[None],C,.28*a,False)
    sample_ids,block_ids=n.BIN_IDS[j];mask=block_ids==i;take=sample_ids==i
    s.blocks(m.BC[mask],C,a);s.dots(m.EP[take],7,G,a)
    margin(s);s.c.save();s.c.saveLayerAlpha(None,int(255*a))
    s.txt(74,182,axis+' swaths',42,W,1,2)
    s.txt(74,235,'Mean gold  /  g/t',25,M)
    pxy=axes(s,125,558,416,263,3,[0,1,2,3],'Bin along '+axis,[1,4,8,12],12)
    s.line([pxy(i+1,0),pxy(i+1,3)],M,1.5)
    for col,cc,lab in [(2,G,'Composites'),(4,C,'Blocks')]:
        for k in range(i+1):
            if not np.isfinite(rows[k,col]):continue
            p=pxy(k+1,rows[k,col]);s.dot(p,5,cc)
            if k and np.isfinite(rows[k-1,col]):s.line([pxy(k,rows[k-1,col]),p],cc,3)
        val=f'{r[col]:.2f} g/t' if np.isfinite(r[col]) else 'no data'
        s.txt(76,645+col*24,f'{lab:11} {int(r[col-1]):2}    {val}',23,cc,1,3)
    s.c.restore()
    say('Compare equal-length composites with equal-volume blocks in the same slab.',gate(0,11))
    say('A gap means no samples or blocks in that bin. It does not mean zero gold.',gate(11,22))
    say('Different support and uneven drilling can shift local means. These curves check for drift.',gate(22,33))
PQ=np.array([n.center(k) for k in n.FULL]);PITC=np.where(n.ISORE[:,None],grade(n.PG),np.array([135,163,188]))
base=n.key(m.Q);layers=[{base}]
while layers[-1]:layers.append(set(p for k in layers[-1] for p in n.prec(k)))
layers=layers[:-1]
def terrain(s,num,a,highlight=True):
    qu,active,wall=n.pit_surface(num);col=np.tile(rgb('5a9889'),(len(qu),1))
    col+=((qu.mean(1)[:,2]-12)*2)[:,None];col[active]=rgb('d3a675')
    col[active]-=np.abs(qu[active,0,2,None])*.29
    # Show the grade on the newly exposed bench when the next block is ore.
    for k,g in n.ORE.items():
        i=n.COLINDEX[k[:2]]
        if active[i] and qu[i,0,2]==(k[2]+1)*14:col[i]=grade(g)
    boundary=[]
    for idx,(i,j) in enumerate(n.COLS):
        if i in (n.PLO[0],n.PHI[0]-1) or j in (n.PLO[1],n.PHI[1]-1):
            for side,ok in enumerate((j==n.PLO[1],i==n.PHI[0]-1,j==n.PHI[1]-1,i==n.PLO[0])):
                if ok:boundary.append(qu[idx,[side,(side+1)%4]])
    lip=np.asarray(boundary)
    base=lip.copy();base[:,:,2]=n.cover(lip[:,:,:2])
    foot=base.copy();foot[:,:,2]=min(n.ZMIN)-14
    def strip(u,v):return np.concatenate([u,v[:,::-1]],axis=1)
    colors=np.vstack([col,np.tile(rgb('ae7654'),(len(wall),1)),np.tile(T,(len(lip),1)),np.tile(rgb('49677c'),(len(lip),1))])
    s.solid(np.concatenate([qu,wall,strip(lip,base),strip(base,foot)]),colors,a)
    if num and highlight:
        i=n.CID[num-1];s.path(qu[i,[0,1,2,3,0]],G,3,a)
        s.dot(s.p(qu[i].mean(0)),6,W,a,True)
def pit(s,k,t,az,e,gate,txt,say):
    centre=np.array([0.,0.,-44]);roof=np.array([0.,0.,-14])
    if k==10:
        fly(s,[(0,J,235,.46,1035),(6,centre,648,.48,1035),(10,m.Q,96,.4,1035),(16,m.Q,96,.38,1035),(21,centre,545,.36,1035),(31,centre,611,.53,1035),(37,roof,730,.71,1035)],t,az)
        s.blocks(m.BC,BCLR,1-e(5,9))
        a=gate(.1,9,2)
        if a:s.dots(PQ[:int(len(PQ)*e(0,5))],1.5,D,.39*a)
        s.blocks([m.Q],BCLR[m.TARGET],gate(6,23))
        for i,layer in enumerate(layers[1:],1):
            a=gate(12 if i==1 else 16+(i-2)*.52,24)
            if not a:continue
            q=np.array([n.center(tup) for tup in sorted(layer)])
            if i==1:
                for pp in q:s.path([m.Q,pp],G,3,a)
            s.blocks(q,T,.82*a,13.4)
        if t>21:
            a=gate(21,35,2)
            s.dots(PQ,1.35,D,.18*a)
            count=int(n.N*e(23,31));s.blocks(n.PIT[:count],PITC[:count],a*.82)
            s.blocks(m.BC,BCLR,.77*a)
            s.solid(n.TOPOQUADS,C,.18*gate(25,33),False)
            terrain(s,0,e(32,36),False)
        margin(s)
        txt('What must move?',[(f'{len(PQ):,} blocks',C,1,30),'Include the waste above','and around the deposit.'],gate(-1,6))
        txt('Price one block',[('Illustrative CAD',G),('2.7 t/m³   ×   2,744 m³',M,3,24),(f'{n.TONNES:,.1f} t   at   {n.ORE[base]:.3f} g/t',W,3,22),('Recover 90% at $85/g',C,0,25,e(7,8)),('Mine $3/t   •   Mill $15/t',M,0,25,e(8,9)),('t × [max(0, g × 0.90 × 85 − 15) − 3]',W,2,23,e(8,9)),(f'Net  ${n.value(base):,.0f}',G,1,34,e(9,10))],gate(6,12.4),188)
        txt('Five prerequisites',[('One directly above.',G),'Four offset by one block.',('Repeat upwards until',M,0,26,e(15,16)),('you reach the surface.',M,0,26,e(15,16)),(f'{sum(map(len,layers))-1} required for this block',C,0,24,e(20,21))],gate(12.4,22))
        txt('Maximum closure',[('Keep a block only with',M),'all its prerequisites.',('Maximise their net sum.',G,0,27,e(23,24)),('Minimum cut separates',C,0,26,e(25,26)),('selected blocks from waste',C,0,26,e(25,26)),('that can stay in place.',C,0,26,e(25,26))],gate(22,31))
        txt('The selected pit',[(f'{n.ISORE.sum():,} ore blocks',G),(f'{(~n.ISORE).sum():,} waste blocks',M),('All modelled ore is selected.',C,0,25),'Start from intact ground.'],e(31,32))
        say('Block centres below topography enter the grid. Every selected parent counts in full.',gate(0,6))
        say('Waste costs money to mine. Process a block only when recovered revenue covers milling.',gate(6,12.4))
        say('This gives a nominal 45° slope along grid axes. It is a teaching assumption.',gate(12.4,22))
        say('A dependency costs more to cut than all positive values combined.',gate(22,31))
        say('This economic limit omits ramps, dilution, geotechnical design and discounting.',gate(31,37))
    else:
        b=e(38,44);u=lim((t-1)/35);count=min(n.N,int(n.N*(1-(1-u)**1.36)))
        fly(s,[(0,roof,730,.71,1035),(9,centre,731,.69,1035),(26,centre,759,.95,1035),(36,centre,745,.91,1035),(46,centre,706,.62,820)],t,az+.91*e(0,46))
        terrain(s,count,1,t<36)
        margin(s,1-b)
        i=max(0,count-1)
        txt('Bench by bench' if t<36 else 'The final pit',[(f'{count:,} / {n.N:,} blocks',C,1,29),
            (f'Floor   {n.ZMIN[i]:.0f} m    '+('ore' if n.ISORE[i] else 'waste'),G,3,24,gate(1,36)),
            (f'Ore      {n.CUMORE[count]/1e6:6.3f} Mt',M,3,25),(f'Waste    {n.CUMWASTE[count]/1e6:6.3f} Mt',M,3,25),
            ('Recovered gold',W,0,24),(f'{n.RECOVERED[count]/1000:,.1f} kg',G,1,31),
            (f'CAD {n.CUMVAL[count]/1e6:+.2f} million',C if n.CUMVAL[count]>=0 else R,1,27)],1-b,183)
        say('Waste comes first. Its cost is already in the running total.',gate(0,18))
        say('Only mill feed adds recovered gold. Every tonne carries a mining cost.',gate(18,35))
        say('A feasible extraction order for a synthetic deposit. No production schedule is implied.',gate(35,42))
        say('Beneath the collars     /     A synthetic geological model',gate(42,46),G)
