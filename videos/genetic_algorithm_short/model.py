"""Seeded discrete forward-flight genetic algorithm. No hand-authored successful path."""
import random
N=48
STEPS=14
START=4
GOAL=4
GATES={4:{1,2},9:{6,7}}

def evaluate(genes):
    x=START
    path=[(0,x)]
    for step,dx in enumerate(genes,1):
        nx=x+dx
        if not 0<=nx<=8: break
        if step in GATES and nx not in GATES[step]: break
        x=nx
        path.append((step,x))
    k=len(path)-1
    target=next((v for s,v in GATES.items() if s>k),{GOAL})
    distance=min(abs(x-t) for t in target)
    success=k==STEPS and x==GOAL
    return k*10-distance,path,success

def evolve(seed=0):
    rng=random.Random(seed)
    pop=[tuple(rng.choice((-1,0,1)) for _ in range(STEPS)) for _ in range(N)]
    history=[]
    example=None
    for g in range(51):
        ranked=sorted(pop,key=lambda a:evaluate(a)[0],reverse=True)
        history.append(tuple(ranked))
        def select():return max(rng.sample(pop,4),key=lambda a:evaluate(a)[0])
        new=ranked[:2]
        while len(new)<N:
            a,b=select(),select()
            cut=rng.randrange(1,STEPS)
            raw=a[:cut]+b[cut:]
            child=list(raw)
            for j in range(STEPS):
                if rng.random()<.065:
                    child[j]=rng.choice([v for v in (-1,0,1) if v!=child[j]])
            if g==0 and example is None and tuple(child)!=raw:
                example=(a,b,cut,raw,tuple(child))
            new.append(tuple(child))
        pop=new
    return history,example

HISTORY,EXAMPLE=evolve()
def wins(g):return sum(evaluate(a)[2] for a in HISTORY[g])
assert wins(0)==0 and wins(8)>0 and all(wins(g)==0 for g in range(8))
assert wins(20)==18 and wins(50)==16
assert all(evaluate(HISTORY[g][0])[0]>=evaluate(HISTORY[g-1][0])[0] for g in range(1,51))
assert EXAMPLE is not None
