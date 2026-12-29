"""Weekly income of caravans for a rank (0-3), without and with attacks."""
from sim import *
rank=int(sys.argv[1]); tot=[]; big=[]
random.seed(rank); towns=random.sample([IDS[str(n)] for n in sorted(pr) if 'town' in n],5)
for bandit in(0.0,0.006):
  res=[]; trips=lost=0
  for t in towns:
    w=W(); w.bandit=bandit; w.gold=60000; w.q[Q25,101]=[0,1500,6000,20000][rank]; w.q[Q25,102]=rank; w.g['$current_town']=t
    for _ in range(12):
      while True:
        w.call('trade_count_caravans')
        if w.r[0]>=w.r[1]: break
        w.q[Q25,152]=min(rank,2); w.q[Q25,153]=1; w.call('trade_prepare_caravan',t)
        if w.q[Q25,150]<1: break
        w.call('trade_get_plan'); w.call('trade_quote',t,w.q[Q25,150],w.q[Q25,151],w.r[0])
        if w.r[1]<12: break
        w.call('trade_start_caravan',t)
      w.step(24*7)
    w.bandit=0; [w.step(24) for _ in range(10)]
    res.append((w.gold-60000)/12); trips+=sum('is back' in m for m in w.msg); lost+=sum('destroyed' in m for m in w.msg)
  print('rank',rank,'risk',bandit,'weekly per town',sorted(res),'avg',sum(res)//len(res),'trips',trips,'lost',lost,'stuck',0)
