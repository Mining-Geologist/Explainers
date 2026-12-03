"""Opt-in strict portrait text checks at animation endpoints and narration beats."""
from manim import Text, MathTex
from explainer.short_visuals import PortraitScene

class CheckedPortraitScene(PortraitScene):
    def audit_layout(self,label=""):
        leaves=[]; seen=set()
        for obj in self.mobjects:
            for m in obj.get_family():
                if id(m) in seen or not isinstance(m,(Text,MathTex)):
                    continue
                seen.add(id(m))
                if not any(x.get_fill_opacity()>.06 for x in m.get_family()):
                    continue
                leaves.append(m)
        boxes=[(m,m.get_left()[0],m.get_right()[0],m.get_bottom()[1],m.get_top()[1]) for m in leaves]
        issues=[]
        for m,l,r,b,t in boxes:
            if l < -2.05 or r > 1.82 or b < -3.12 or t > 3.42:
                issues.append("OFF-FRAME: portrait text outside safe area: "+str(getattr(m,"text",getattr(m,"tex_string","")))[:60])
        for i,(a,l,r,b,t) in enumerate(boxes):
            for c,cl,cr,cb,ct in boxes[i+1:]:
                if a in c.get_family() or c in a.get_family():continue
                if min(r,cr)-max(l,cl)>.045 and min(t,ct)-max(b,cb)>.045:
                    issues.append("OVERLAP: "+str(getattr(a,"text",getattr(a,"tex_string","")))[:40]+" / "+str(getattr(c,"text",getattr(c,"tex_string","")))[:40])
        if issues:
            raise RuntimeError("Portrait layout gate ("+label+"):\n"+"\n".join(issues))

    def play(self,*args,**kwargs):
        result=super().play(*args,**kwargs)
        self.audit_layout("animation endpoint")
        return result
