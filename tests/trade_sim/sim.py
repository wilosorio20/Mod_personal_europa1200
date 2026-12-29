"""Runs the trade scripts and menus of the module outside the game.

A small interpreter of the operations they use, on the map and prices of a real
save. Python 2.7, like the module system:

    py -2.7 tests/trade_sim/test_trade.py     checks, a few seconds
    py -2.7 tests/trade_sim/income.py 0       income of caravans by rank (0-3)
"""
from __future__ import print_function
import sys,random,collections,json,os,math,re
sys.dont_write_bytecode=True
HERE=os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0,os.path.join(HERE,'..','..','source'))
import header_operations as H, module_scripts as MS, module_game_menus as MM, module_parties as MP
import ID_parties as IP, ID_items as II, ID_troops as IT, ID_quests as IQ, ID_factions as IF
import module_items as MI
N={}
for k,v in vars(H).items():
  if isinstance(v,(int,long)) and not k.startswith('_') and v>0 : N.setdefault(v,k)
N[3]='try_end'; N[4]='try_begin'
SC={s[0]:s[1] for s in MS.scripts}; MN={m[0]:m for m in MM.game_menus}
# Prices of a real save. Prices of villages equal to 1000 are left out.
pr={}
for _n,_a in json.load(open(os.path.join(HERE,'prices.json'))).items():
  pr[_n]=dict((k,1000) for k in range(250,284)) if 'village' in _n else {}
  pr[_n].update((int(k),v) for k,v in _a.items())
PX={}
for i,p in enumerate(MP.parties):
  for z in p:
    if isinstance(z,tuple) and len(z)==2 and not isinstance(z[0],(str,list,tuple)): PX[i]=z
IDS={}
for M in(IP,II,IT,IQ,IF):
  for k,v in vars(M).items():
    if isinstance(v,(int,long)): IDS[k]=v
def cid(x):
  if isinstance(x,str) and x[0] not in ':$@' and x in IDS: return IDS[x]
  return x
Q25=IDS['qst_blank_quest_25']; Q27=IDS['qst_blank_quest_27']
BASE={IDS['itm_spice']+i:0 for i in range(34)}
for it in MI.items:
  k='itm_'+it[0]
  if IDS.get(k) in BASE: BASE[IDS[k]]=it[5]
class Fail(Exception): pass
class W:
  def __init__(s):
    s.q=collections.Counter(); s.g=collections.Counter(); s.r=collections.Counter(); s.S={}; s.ps={}; s.hours=240.0; s.gold=10000
    for n,a in pr.items():
      s.ps[IDS[str(n)]]=dict(a)
    s.pos=dict(PX); s.act=set(PX); s.ai={}; s.mem=collections.Counter(); s.fac=collections.Counter(); s.next=5000; s.msg=[]; s.jump=[]; s.calls=collections.Counter(); s.ts=collections.Counter(); s.rel=20; s.disabled=False; s.bandit=0.0; s.party=0; s.wars=set()
    s.g['$g_player_town_house']=0
  def day(s): return int(s.hours//24)
  def v(s,x,L):
    if isinstance(x,str):
      if x[0]==':':
        if x not in L: raise SystemExit('unset local '+x)
        return L[x]
      if x[0]=='$': return s.g[x]
      return cid(x)
    if isinstance(x,(int,long)) and x>=(1<<56) and (x>>56)==1: return s.r[x&0xff]
    return x
  def set(s,x,val,L):
    if isinstance(x,str): (L if x[0]==':' else s.g)[x]=val
    else: s.r[x&0xff]=val
  def dist(s,a,b):
    p,q=s.pos[a],s.pos[b]; return int(math.hypot(p[0]-q[0],p[1]-q[1]))
  def call(s,name,*a):
    name=name.replace('script_','')
    own=name.startswith('trade_') or name in('get_house_child','house_add_child')
    if not own:
      s.calls[name]+=1
      if name=='troop_get_relation_with_troop': s.r[0]=s.rel
      if name=='change_player_relation_with_center': s.ps[a[0]][26]=s.ps[a[0]].get(26,0)+a[1]
      if name=='change_player_relation_with_troop': s.rel+=a[1]
      return
    try: s.run(SC[name],{},a,name)
    except Fail: print('  !! script failed at top level:',name)
  def st(s,t,L=None):
    if t[0]!='@': return t
    t=t[1:].replace('{!}','')
    t=re.sub(r'\{s(\d+)\}',lambda m:s.S.get(int(m.group(1)),'<UNSET s%s>'%m.group(1)),t)
    t=re.sub(r'\{reg(\d+)\?([^:}]*):([^}]*)\}',lambda m:m.group(2) if s.r[int(m.group(1))] else m.group(3),t)
    return re.sub(r'\{reg(\d+)\}',lambda m:str(s.r[int(m.group(1))]),t)
  def run(s,ops,L,a=(),nm=''):
    n_ops=len(ops); i=0; orr=False
    nam=lambda o:N[(o[0] if isinstance(o,tuple) else o)&0x3fffffff]
    def skip(i,els):
      d=0
      while True:
        n=nam(ops[i])
        if n in('try_begin','try_for_range','try_for_parties'): d+=1
        elif n=='try_end':
          if d==0: return i
          d-=1
        elif n=='else_try' and d==0 and els: return i
        i+=1
    st=[]
    while i<n_ops:
      o=ops[i] if isinstance(ops[i],tuple) else (ops[i],)
      neg=bool(o[0]&0x80000000); oro=bool(o[0]&0x40000000); n=nam(o); p=o[1:]; V=lambda k:s.v(p[k],L); ok=True; i+=1
      sr=lambda k:p[k]&0xff
      if n=='try_begin': st.append(None);continue
      if n=='try_for_range':
        lo,hi=V(1),V(2)
        if lo<hi: st.append([i,p[0],lo,p[2]]); L[p[0]]=lo
        else: i=skip(i,False)+1
        continue
      if n=='try_end':
        f=st.pop()
        if f:
          f[2]+=1
          if f[2]<s.v(f[3],L): L[f[1]]=f[2]; st.append(f); i=f[0]
        continue
      if n=='else_try': i=skip(i,False)+1; st.pop(); continue
      T=dict(eq=lambda x,y:x==y,gt=lambda x,y:x>y,ge=lambda x,y:x>=y,lt=lambda x,y:x<y,le=lambda x,y:x<=y,neq=lambda x,y:x!=y)
      if n in T: ok=T[n](V(0),V(1))
      elif n=='quest_slot_eq': ok=s.q[V(0),V(1)]==V(2)
      elif n=='quest_slot_ge': ok=s.q[V(0),V(1)]>=V(2)
      elif n=='party_slot_eq': ok=s.ps.get(V(0),{}).get(V(1),0)==V(2)
      elif n=='party_slot_ge': ok=s.ps.get(V(0),{}).get(V(1),0)>=V(2)
      elif n=='troop_slot_eq': ok=s.ts[V(0),V(1)]==V(2)
      elif n=='troop_slot_ge': ok=s.ts[V(0),V(1)]>=V(2)
      elif n=='party_is_active': ok=V(0) in s.act
      elif n=='is_between': ok=V(1)<=V(0)<V(2)
      elif n=='store_script_param': s.set(p[0],a[V(1)-1],L)
      elif n in('store_script_param_1','store_script_param_2'): s.set(p[0],a[int(n[-1])-1],L)
      elif n=='assign': s.set(p[0],V(1),L)
      elif n in('val_add','val_sub','val_mul','val_div','val_max','val_min','val_mod'):
        c=s.v(p[0],L);d=V(1); s.set(p[0],{'val_add':lambda:c+d,'val_sub':lambda:c-d,'val_mul':lambda:c*d,'val_div':lambda:int(float(c)/d),'val_max':lambda:max(c,d),'val_min':lambda:min(c,d),'val_mod':lambda:c%d}[n](),L)
        assert abs(s.v(p[0],L))<2**31
      elif n=='val_clamp': s.set(p[0],max(V(1),min(s.v(p[0],L),V(2)-1)),L)
      elif n=='store_add': s.set(p[0],V(1)+V(2),L)
      elif n=='store_sub': s.set(p[0],V(1)-V(2),L)
      elif n=='store_mul': s.set(p[0],V(1)*V(2),L)
      elif n=='store_div': s.set(p[0],int(float(V(1))/V(2)),L)
      elif n=='store_mod': s.set(p[0],V(1)%V(2),L)
      elif n=='store_current_day': s.set(p[0],s.day(),L)
      elif n=='store_current_hours': s.set(p[0],int(s.hours),L)
      elif n=='store_random_in_range': s.set(p[0],random.randrange(V(1),V(2)),L)
      elif n=='quest_set_slot': s.q[V(0),V(1)]=V(2)
      elif n=='quest_get_slot': s.set(p[0],s.q[V(1),V(2)],L)
      elif n=='party_set_slot': s.ps.setdefault(V(0),{})[V(1)]=V(2)
      elif n=='party_get_slot': s.set(p[0],s.ps.get(V(1),{}).get(V(2),0),L)
      elif n=='store_item_value': s.set(p[0],BASE[V(1)],L)
      elif n=='store_troop_gold': s.set(p[0],s.gold,L)
      elif n=='troop_add_gold': s.gold+=V(1)
      elif n=='troop_remove_gold':
        s.gold-=V(1); assert s.gold>=0,'negative gold'
      elif n=='store_distance_to_party_from_party': s.set(p[0],s.dist(V(1),V(2)),L)
      elif n=='store_faction_of_party': s.set(p[0],1000+V(1) if V(1)<5000 else s.fac[V(1)],L)
      elif n=='store_relation': s.set(p[0],-10 if V(1) in s.wars or V(2) in s.wars else 0,L)
      elif n=='party_get_battle_opponent': s.set(p[0],-1,L)
      elif n=='spawn_around_party': s.next+=1; s.r[0]=s.next; s.act.add(s.next); s.pos[s.next]=s.pos.get(V(0),(0,0)); s.ps[s.next]={}
      elif n=='remove_party': s.act.discard(V(0))
      elif n=='party_clear': s.mem[V(0)]=0
      elif n=='party_add_members': s.mem[V(0)]+=V(2)
      elif n=='party_get_num_companions': s.set(p[0],s.mem[V(1)],L)
      elif n=='party_set_faction': s.fac[V(0)]=V(1)
      elif n=='party_set_ai_object': s.ai[V(0)]=V(1)
      elif n=='party_relocate_near_party': s.pos[V(0)]=s.pos[V(1)]; s.msg.append('RELOCATED')
      elif n=='jump_to_menu': s.jump.append(p[0].replace('mnu_',''))
      elif n in('display_message','display_log_message'): s.msg.append(s.st(p[0]))
      elif n=='str_store_string': s.S[sr(0)]=s.st(p[1]) if isinstance(p[1],str) else '?'
      elif n=='str_store_string_reg': s.S[sr(0)]=s.S.get(sr(1),'<UNSET>')
      elif n=='str_clear': s.S[sr(0)]=''
      elif n=='str_store_party_name': s.S[sr(0)]=MP.parties[V(1)][1] if V(1)<len(MP.parties) else 'party'
      elif n=='str_store_item_name': s.S[sr(0)]=MI.items[V(1)][1]
      elif n=='str_store_troop_name': s.S[sr(0)]='Lord%d'%V(1)
      elif n=='disable_menu_option': s.disabled=True
      elif n=='call_script': s.call(p[0],*[s.v(x,L) for x in p[1:]])
      elif n in('set_spawn_radius','party_set_name','party_set_ai_behavior','party_set_ai_patrol_radius','change_screen_return','set_background_mesh'): pass
      else: raise SystemExit('unhandled '+n+' in '+nm)
      if neg: ok=not ok
      if oro: orr=orr or ok; continue
      ok=ok or orr; orr=False
      if not ok:
        if not st: raise Fail()
        if st[-1]: i=skip(i,False); continue
        j=skip(i,True)
        i=j+1 if nam(ops[j])=='else_try' else j
  def menu(s,name,show=False):
    m=MN[name]; s.jump=[]
    try: s.run(m[4],{},(),name)
    except Fail: print('menu ops failed',name)
    txt=s.st('@'+m[2]); assert 'UNSET' not in txt,(name,txt)
    if show: print('\n[%s] %s'%(name,txt.replace('^','\n   ')))
    out={}
    for o in m[5]:
      s.disabled=False
      try: s.run(o[1],{},(),o[0])
      except Fail: continue
      t=s.st('@'+o[2].replace('_',' ')); assert 'UNSET' not in t,t
      out[o[0]]=(s.disabled,o[3])
      if show: print('   %s %s'%('x' if s.disabled else '>',t))
    return out
  def pick(s,name,opt,show=False):
    o=s.menu(name,show); assert opt in o,(opt,sorted(o)); assert not o[opt][0],('disabled',opt)
    s.jump=[]; s.run(o[opt][1],{},(),opt)
  def step(s,h=1):
    for _ in range(h):
      s.hours+=1
      for p in list(s.act):
        if p>=5000 and p in s.ai and s.ps[p].get(0)==40:
          t=s.pos[s.ai[p]]; q=s.pos[p]; d=math.hypot(t[0]-q[0],t[1]-q[1]); m=5.0
          s.pos[p]=t if d<=m else (q[0]+(t[0]-q[0])*m/d,q[1]+(t[1]-q[1])*m/d)
          if d>m and random.random()<s.bandit: s.act.discard(p)
      s.call('trade_hourly_events')
      if int(s.hours)%24==0:
        s.call('trade_daily_events')
        for n in pr:    # prices drift back towards their usual level
          if 'town' in n:
            z=s.ps[IDS[str(n)]]
            for k in range(250,284): z[k]+=int((pr[n][k]-z[k])*.04)
