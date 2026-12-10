"""Original animated Gray-Scott simulations and live finite difference explanation."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from explainer.short_visuals import *
from explainer.portrait_quality import CheckedPortraitScene
from videos.reaction_diffusion_short.narration import NARRATION
from videos.reaction_diffusion_short.model import *
from PIL import Image,ImageDraw,ImageFont
CANVAS=720
BG=(14,17,23,255)
PALETTE=np.array([[12,21,36],[20,63,100],[23,137,157],[104,211,182],[249,219,115],[255,244,207]],float)
F,K=PARAMS[0]
def colors(v,relief=True):
    p=np.clip(v/.42,0,1)*(len(PALETTE)-1)
    idx=np.minimum(p.astype(int),len(PALETTE)-2)
    rgb=PALETTE[idx]*(1-(p-idx)[...,None])+PALETTE[idx+1]*(p-idx)[...,None]
    if relief:
        dy,dx=np.gradient(v)
        # Shaded concentration map, not physical topography.
        shade=np.clip(.86+2.8*(-dx-dy),.63,1.18)
        rgb=rgb*shade[...,None]+8
    return np.uint8(np.clip(rgb,0,255))
def tile(v,n,relief=True):
    return Image.fromarray(colors(v,relief)).resize((n,n),Image.Resampling.BICUBIC).convert("RGBA")
def font(n):
    p=Path("/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf")
    if not p.exists():p=Path("/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf")
    return ImageFont.truetype(str(p),n)
def text_img(d,xy,s,n=25,col=(230,240,246,255),anchor="la"):
    d.text(xy,str(s),font=font(n),fill=col,anchor=anchor)
def render(t=0.,mode="single",f=F,k=K,reaction=True,zoom=1.):
    im=Image.new("RGBA",(CANVAS,CANVAS),BG);d=ImageDraw.Draw(im)
    if mode=="compare":
        n=338
        for j,react in enumerate((False,True)):
            x=12+j*358
            _,v=sample(t,F,K,react)
            text_img(d,(x+n/2,150),"Diffusion only" if not react else "With reaction",27,anchor="ma")
            im.paste(tile(v,n),(x,195))
            text_img(d,(x+n/2,557),f"SD: {v.std():.3f}",25,anchor="ma")
        text_img(d,(360,630),f"Same initial grid  |  step {int(t):,}",24,anchor="ma")
    elif mode=="three":
        n=228
        for j,(a,b) in enumerate(PARAMS):
            x=10+j*236;_,v=sample(t,a,b)
            im.paste(tile(v,n),(x,216))
            text_img(d,(x+n/2,463),f"F={a:.4f}",21,anchor="ma")
            text_img(d,(x+n/2,495),f"k={b:.4f}",21,anchor="ma")
        text_img(d,(360,578),f"Same seeds  |  step {int(t):,}",26,anchor="ma")
    else:
        u,v=sample(t,f,k,reaction)
        if mode=="seed":
            im.paste(tile(v,650,False),(35,30))
            for a in range(35,686,650//16):
                d.line((a,30,a,680),fill=(160,190,211,65),width=1)
            for a in range(30,681,650//16):
                d.line((35,a,685,a),fill=(160,190,211,65),width=1)
        else:
            n=680
            img=tile(v,max(n,round(n*zoom)))
            w=img.width;lo=(w-n)//2
            im.paste(img.crop((lo,lo,lo+n,lo+n)),(20,5))
        text_img(d,(360,696),f"Step {int(t):,}  |  B concentration",22,anchor="ms")
    return np.array(im)
def picture(**kw):
    return ImageMobject(render(**kw)).scale_to_fit_width(3.76).move_to([-.12,.23,0])
def change(scene,img,**kw):
    out=picture(**kw);scene.play(FadeIn(out),run_time=.45);scene.remove(img);return out
def animate(scene,img,a,b,t,**kw):
    last=[None]
    def update(m,alpha):
        step=a+(b-a)*alpha
        key=round(step,2)
        if key==last[0]:return
        last[0]=key
        m.pixel_array[:]=render(t=step,**kw)
    scene.play(UpdateFromAlphaFunc(img,update),run_time=t,rate_func=linear)
def duration(t,leave=.6,cap=20):
    return max(.5,min(cap,t.get_remaining_duration(-leave)))
def reset(scene,keep):
    objs=[m for m in scene.mobjects if m not in keep and not (isinstance(m,Text) and m.get_center()[1]<-2.5)]
    if objs:scene.play(*[FadeOut(m) for m in objs],run_time=.5)
class S1_Pattern(CheckedPortraitScene):
    def construct(self):
        n=NARRATION["S1_Pattern"]
        h=title("This maze grew by itself")
        s=sub("Gray–Scott reaction–diffusion")
        img=picture(t=2500,zoom=1.10)
        with self.beat(n[0],"Every pixel follows the same rules") as t:
            self.add(h,s,img)
            animate(self,img,2500,5500,duration(t),zoom=1.10)
        with self.beat(n[1],"A everywhere, B in small patches") as t:
            img=change(self,img,t=0,mode="seed")
            self.play(Transform(h,title("Start with two chemicals")),Transform(s,sub("128 × 128 concentration grid")),run_time=.6)
            animate(self,img,0,0,1.0,mode="seed")
        with self.beat(n[2],"Diffusion spreads concentration") as t:
            img=change(self,img,t=0,reaction=False)
            self.play(Transform(h,title("Diffusion alone")),Transform(s,sub("No reaction, feed or removal")),run_time=.5)
            animate(self,img,0,5500,duration(t),reaction=False)
class S2_Rules(CheckedPortraitScene):
    def construct(self):
        n=NARRATION["S2_Rules"];h=title("The chemical reaction");s=sub("B promotes its own production")
        self.add(h,s)
        a=Dot([-1.4,.8,0],radius=.19,color=S.BLUE);bs=VGroup(Dot([-.6,.8,0],radius=.19,color=S.YELLOW),Dot([-.14,.8,0],radius=.19,color=S.YELLOW))
        right=VGroup(*[Dot([.24+i*.46,-.65,0],radius=.19,color=S.YELLOW) for i in range(3)])
        rxn=eq(r"A+2B\longrightarrow3B",S.WHITE,.92).move_to([-.12,1.65,0])
        rate=eq(r"R=AB^2",S.YELLOW,1.05).move_to([-.12,-1.62,0])
        with self.beat(n[0],"A is consumed; B is produced"):
            self.play(Write(rxn),FadeIn(a),FadeIn(bs),run_time=1.2)
            self.play(a.animate.move_to([-.12,-.05,0]),bs.animate.shift([.2,-.85,0]),run_time=1.2)
            self.play(FadeOut(a),FadeOut(bs),FadeIn(right),run_time=.65)
            self.play(Write(rate),run_time=.8)
        with self.beat(n[1],"Reaction + diffusion + feed and removal") as t:
            self.play(FadeOut(right),FadeOut(rxn),FadeOut(rate),Transform(h,title("Two coupled equations")),Transform(s,sub("A diffuses twice as fast as B")),run_time=.6)
            e1=eq(r"\frac{\partial A}{\partial t}=D_A\nabla^2 A-AB^2+F(1-A)",S.BLUE,.88).move_to([-.12,1.40,0])
            e2=eq(r"\frac{\partial B}{\partial t}=D_B\nabla^2 B+AB^2-(F+k)B",S.YELLOW,.88).move_to([-.12,.42,0])
            d1=eq(r"D_A=0.16,\quad D_B=0.08",S.WHITE,.9).move_to([-.12,-.62,0])
            d2=at(label("F: feed  •  k: kill",27,S.GREY),-.12,-1.58)
            self.play(Write(e1),run_time=1.4);self.play(Write(e2),run_time=1.4);self.play(Write(d1),FadeIn(d2),run_time=1.1)
        with self.beat(n[2],"Update all cells simultaneously") as t:
            self.play(*[FadeOut(x) for x in (e1,e2,d1,d2)],Transform(h,title("Turn equations into pixels")),Transform(s,sub("Five-point finite difference")),run_time=.5)
            # Actual discrete stencil; values taken from a seeded initial state.
            u,v=initial();i,j=64,71
            positions=[(i,j),(i-1,j),(i+1,j),(i,j-1),(i,j+1)]
            coords=[(0,.55),(0,1.40),(0,-.30),(-.85,.55),(.85,.55)]
            cells=VGroup()
            for (a,b),(x,y) in zip(positions,coords):
                box=Square(side_length=.76,color=S.TEAL,fill_color=S.BG,fill_opacity=1).move_to([x-.12,y,0])
                val=at(label(f"{v[a,b]:.2f}",22,S.WHITE,width=.63),x-.12,y)
                cells.add(VGroup(box,val))
            laplace=eq(r"\nabla_h^2 B=B_N+B_S+B_E+B_W-4B_C",S.WHITE,.72).move_to([-.12,-1.30,0])
            val=eq(r"B^{n+1}=B^n+\Delta t\,\partial_t B",S.TEAL,.8).move_to([-.12,-1.98,0])
            self.play(LaggedStart(*[FadeIn(c) for c in cells],lag_ratio=.15),run_time=1.4)
            self.play(Write(laplace),run_time=1.1);self.play(Write(val),run_time=1.)
class S3_Competition(CheckedPortraitScene):
    def construct(self):
        n=NARRATION["S3_Competition"];h=title("Same seeds, different fate");s=sub("Identical diffusion coefficients")
        img=picture(t=0,mode="compare");self.add(h,s,img)
        with self.beat(n[0],"Diffusion smooths; reaction sustains contrast") as t:
            animate(self,img,0,2200,duration(t),mode="compare")
        with self.beat(n[1],"Complexity emerges from local rules") as t:
            animate(self,img,2200,5500,duration(t,leave=2.0),mode="compare")
            img=change(self,img,t=5500)
            self.play(Transform(h,title("An emergent labyrinth")),Transform(s,sub("No drawn pattern or template")),run_time=.55)
class S4_Parameters(CheckedPortraitScene):
    def construct(self):
        n=NARRATION["S4_Parameters"];h=title("Change two parameters");s=sub("Same seeds, same diffusion")
        img=picture(t=0,mode="three");self.add(h,s,img)
        with self.beat(n[0],"Only feed and kill rates change") as t:
            animate(self,img,0,5500,duration(t),mode="three")
        with self.beat(n[1],"A model of self-organized patterns") as t:
            img=change(self,img,t=2000,f=PARAMS[1][0],k=PARAMS[1][1])
            self.play(Transform(h,title("The shapes are emergent")),Transform(s,sub("A numerical chemical model")),run_time=.55)
            animate(self,img,2000,5500,duration(t),f=PARAMS[1][0],k=PARAMS[1][1])
        with self.beat(n[2],"Reaction–diffusion") as t:
            img=change(self,img,t=2600,f=PARAMS[2][0],k=PARAMS[2][1],zoom=1.12)
            self.play(Transform(h,title("Math can grow a pattern")),Transform(s,sub("Two coupled differential equations")),run_time=.5)
            animate(self,img,2600,5500,duration(t),f=PARAMS[2][0],k=PARAMS[2][1],zoom=1.12)
