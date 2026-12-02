from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from explainer.short_visuals import *
from videos.fourier_transform_short.narration import NARRATION

T=np.arange(120)/120
A=np.cos(TAU*2*T)
B=.55*np.cos(TAU*5*T)
M=A+B
F=np.arange(1,9)
COEF=np.array([2*abs(np.mean(M*np.exp(-1j*TAU*f*T))) for f in F])
assert np.allclose(COEF,[0,1,0,0,.55,0,0,0])

def wave(ax,v,col):
    return lineplot(ax,T,v,col,3)

class S1_MixedWaves(PortraitScene):
    def construct(self):
        n=NARRATION["S1_MixedWaves"];h=title("Can you unmix a wave?")
        top=axes([0,1,.25],[-1.6,1.6,1],1.22,1.45)
        low=axes([0,1,.25],[-1.6,1.6,1],-.88,1.45)
        mix=wave(top,M,S.YELLOW)
        with self.beat(n[0],"Two hidden frequencies"):
            self.play(FadeIn(h),Create(top),Create(mix),run_time=2.5)
            self.play(FadeIn(sub("The signal",2.28,S.YELLOW)))
        a=wave(top,A,S.BLUE);b=wave(low,B,S.PINK)
        plus=at(label("+",36,S.WHITE),-.12,.05)
        with self.beat(n[1],"2 Hz + 5 Hz"):
            self.play(Transform(mix,a),Create(low),Create(b),FadeIn(plus),run_time=2)
            self.play(FadeIn(at(label("2 cycles / second",22,S.BLUE),-.12,2.0)),
                FadeIn(at(label("5 cycles / second",22,S.PINK),-.12,-1.96)))
        with self.beat(n[2],"Separate the frequencies"):
            self.play(FadeOut(top,low,mix,b,plus),*[FadeOut(m) for m in list(self.mobjects)
                if isinstance(m,Text) and -2.5<m.get_center()[1]<2.65])
            self.play(FadeIn(card("Fourier transform",.5)),FadeIn(card("Time → frequency",-.55,S.TEAL,29)))

def vector_chain(f):
    # Complex inner product, illustrated as a head-to-tail sum.
    # Use all 120 samples; scale makes the resultant fit the portrait canvas.
    v=M*np.exp(-1j*TAU*f*T)*.036
    c=np.r_[0,np.cumsum(v)]
    def pt(z):return np.array([-.85+z.real,.05+z.imag,0])
    chain=VGroup(*[Line(pt(a),pt(b),color=S.BLUE,stroke_width=1.5,stroke_opacity=.7)
        for a,b in zip(c[:-1],c[1:])])
    end=pt(c[-1]); start=pt(0)
    result=Line(start,end,color=S.YELLOW,stroke_width=5) if abs(c[-1])>1e-6 else Dot(start,color=S.YELLOW,radius=.07)
    return chain,result

class S2_TestFrequency(PortraitScene):
    def construct(self):
        n=NARRATION["S2_TestFrequency"];h=title("Test one frequency")
        a=axes([0,1,.25],[-1.6,1.6,1],1.8,.8)
        v=wave(a,M,S.YELLOW)
        t=ValueTracker(0); center=np.array([-.12,.28,0])
        ring=Circle(radius=.65,color=S.DIM,stroke_width=1.6).move_to(center)
        def arrow():
            x=t.get_value()
            amp=np.cos(TAU*2*x)+.55*np.cos(TAU*5*x)
            ang=-TAU*2*x
            q=center+.38*amp*np.array([np.cos(ang),np.sin(ang),0])
            return Arrow(center,q if np.linalg.norm(q-center)>.025 else center+RIGHT*.025,buff=0,
                color=S.TEAL,stroke_width=3,max_tip_length_to_length_ratio=.3)
        hand=always_redraw(arrow)
        marker=always_redraw(lambda:Dot(a.c2p(t.get_value(),np.cos(TAU*2*t.get_value())+.55*np.cos(TAU*5*t.get_value())),
            color=S.YELLOW,radius=.04))
        with self.beat(n[0],"Rotate at 2 turns per second"):
            self.play(FadeIn(h,a,v,ring,hand,marker))
            self.play(t.animate.set_value(1),run_time=5,rate_func=linear)
        chain,result=vector_chain(2); g=VGroup(chain,result)
        with self.beat(n[1],"Add the rotating arrows"):
            self.play(FadeOut(ring,hand,marker),Create(chain),run_time=2.7)
            self.play(Create(result),FadeIn(at(label("Nonzero sum",24,S.YELLOW),-.12,-1.25)))
        other,zero=vector_chain(3)
        with self.beat(n[2],"3 Hz: the arrows cancel"):
            self.play(Transform(chain,other),Transform(result,zero),run_time=2.7)
            self.play(FadeIn(card("No 3 Hz component",-1.95,S.TEAL,27)))

class S3_Spectrum(PortraitScene):
    def construct(self):
        n=NARRATION["S3_Spectrum"];h=title("The hidden ingredients")
        a=axes([0,9,1],[0,1.15,.5],.85,2.5)
        tx=ticks(a,[0,2,5,8]);ty=yticks(a,[0,1])
        bars=VGroup(*[Line(a.c2p(f,0),a.c2p(f,max(c,.004)),
            color=S.BLUE if f==2 else S.PINK if f==5 else S.DIM,stroke_width=6) for f,c in zip(F,COEF)])
        with self.beat(n[0],"Amplitude versus frequency"):
            self.play(FadeIn(h),Create(a),FadeIn(tx,ty))
            self.play(LaggedStart(*[Create(b) for b in bars],lag_ratio=.2),run_time=2.8)
            self.play(FadeIn(at(label("2 Hz",23,S.BLUE),-.98,2.25)),
                FadeIn(at(label("5 Hz",23,S.PINK),.28,1.56)))
        b=axes([0,1,.25],[-1.6,1.6,1],-1.35,1.15)
        r=wave(b,M,S.YELLOW)
        with self.beat(n[1],"Recombine the two waves"):
            self.play(Create(b),Create(r),run_time=2.3)
        with self.beat(n[2],"Phase matters too"):
            self.play(Indicate(bars[1],color=S.BLUE),Indicate(bars[4],color=S.PINK))
        with self.beat(n[3],"See what is hiding in a signal"):
            self.play(FadeOut(a,tx,ty,bars,b,r),*[FadeOut(m) for m in list(self.mobjects)
                if isinstance(m,Text) and m.get_center()[1]>-2.5])
            self.play(FadeIn(card("Fourier analysis",.65)),FadeIn(card("From waves to ingredients",-.35,S.TEAL,28)))
