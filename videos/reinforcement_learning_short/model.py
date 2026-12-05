"""Original deterministic gridworld; training and displayed paths are computed, not scripted outcomes."""
import random
START=(3,0)
GOAL=(0,3)
PIT=(2,1)
WALLS={(1,1),(1,2)}
ACTIONS=((0,1),(-1,0),(0,-1),(1,0))
ALPHA=.5
GAMMA=.9
STATES=[(r,c) for r in range(4) for c in range(4) if (r,c) not in WALLS|{GOAL,PIT}]
def transition(s,a):
    dr,dc=ACTIONS[a]
    n=(s[0]+dr,s[1]+dc)
    if not (0<=n[0]<4 and 0<=n[1]<4) or n in WALLS:n=s
    reward=10 if n==GOAL else -5 if n==PIT else 0
    return n,reward,n in (GOAL,PIT)
def train():
    q={s:[0.]*4 for s in STATES}
    def copy():return {s:tuple(v) for s,v in q.items()}
    def update(s,a):
        n,r,done=transition(s,a)
        old=q[s][a]
        target=r+(0 if done else GAMMA*max(q[n]))
        q[s][a]+=ALPHA*(target-old)
        return n,r,done
    demonstrations=[]
    for seq in ([0,1],[0,0,0,1,1,1],[0,0,0,1,1,1]):
        s=START; path=[s]
        for a in seq:
            s,r,end=update(s,a);path.append(s)
        assert end
        demonstrations.append((path,r,copy()))
    assert demonstrations[0][1]==-5 and demonstrations[1][1]==10
    assert demonstrations[1][2][(1,3)][1]==5
    assert demonstrations[2][2][(2,3)][1]==2.25
    rng=random.Random(42); snapshots={0:copy()}; rewards=[]
    for ep in range(1,301):
        s=START;eps=max(.08,.8*(1-ep/300));reward=0
        for _ in range(40):
            v=q[s]
            a=rng.randrange(4) if rng.random()<eps else rng.choice([i for i,x in enumerate(v) if x==max(v)])
            s,r,done=update(s,a);reward+=r
            if done:break
        rewards.append(reward)
        if ep in (5,20,100,300):snapshots[ep]=copy()
    s=START; path=[s]
    for _ in range(20):
        a=max(range(4),key=lambda i:q[s][i])
        s,r,done=transition(s,a);path.append(s)
        if done:break
    assert path[-1]==GOAL and len(path)==7
    assert PIT not in path
    return demonstrations,snapshots,rewards,path
DEMO,SNAPSHOTS,REWARDS,FINAL_PATH=train()
