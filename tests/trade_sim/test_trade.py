"""Checks of the trade scripts. See sim.py."""
from __future__ import print_function
from sim import *
import traceback
P = lambda n: IDS['p_' + n]
HOME = P('town_1_1'); BRANCH = P('town_1_2'); V0 = P('village_1_1'); IRON = IDS['itm_iron']


def world(rank=0, gold=100000):
  random.seed(1)
  w = W(); w.gold = gold
  w.q[Q25, 101] = [0, 1500, 6000, 20000][rank]; w.q[Q25, 102] = rank
  at(w, HOME); w.ps[HOME][26] = 40
  return w

def at(w, party):
  w.g['$current_town'] = w.g['$g_encountered_party'] = party

def caravan(w):
  """Sends a caravan and returns its party."""
  w.pick('trade_town', 'trade_go_caravan'); w.pick('trade_route', 'trade_route_go')
  return w.q[Q25, 200]

def until(w, state):
  for _ in range(24 * 30):
    if w.q[Q25, 250] == state: return
    w.step()
  raise AssertionError('state %d never reached' % state)

def farm(w):
  v = [x for x in range(V0, P('salt_mine')) if w.ps.get(x, {}).get(121) == HOME and w.ps[x][35] == 0][0]
  w.q[Q27, 2000 + v - P('town_1_1')] = 1
  at(w, v); w.pick('trade_land', 'trade_land_wool'); at(w, HOME)
  w.q[Q25, 6000 + v - V0] = 500
  return v

def sell(w, mode=0): w.run(SC['game_event_sell_item'], {}, (IRON, mode), 'sell')
def buy(w, mode=0): w.run(SC['game_event_buy_item'], {}, (IRON, mode), 'buy')


def test_caravan_round_trip():
  w = world(); start = w.gold; party = caravan(w)
  paid = start - w.gold; assert paid == 610, paid
  until(w, 2); until(w, 3); until(w, 4); left = w.gold; until(w, 0)
  assert w.gold > left and party not in w.act
  assert any('is back' in m for m in w.msg)

def test_destroyed_caravan_is_lost():
  w = world(); party = caravan(w); left = w.gold
  w.act.discard(party); w.step()
  assert w.q[Q25, 250] == 0 and w.gold == left
  assert any('destroyed' in m for m in w.msg)

def test_follow_only_on_the_road():
  w = world(); party = caravan(w); at(w, party)
  assert 'trade_caravan_follow' in w.menu('trade_caravan')
  for state in (2, 4):
    until(w, state); assert 'trade_caravan_follow' not in w.menu('trade_caravan'), state
    if state == 2: until(w, 3); assert 'trade_caravan_follow' in w.menu('trade_caravan')

def test_no_sale_away_from_the_market():
  w = world(); party = caravan(w); until(w, 2)
  town = w.q[Q25, 240]
  w.q[Q25, 300] = 1; w.ai[party] = P('main_party'); w.pos[party] = w.pos[HOME]
  w.hours = w.q[Q25, 260]; w.step()
  assert w.q[Q25, 250] == 2, 'sold away from the town'
  assert w.ai[party] == town and w.q[Q25, 300] == 0
  until(w, 3); assert w.dist(party, town) <= 5

def test_stores_are_sold():
  w = world(); farm(w); w.call('trade_sell_stores', 1)
  assert w.r[0] > 0; w.call('trade_sell_stores', 0); assert w.r[0] == 0

def test_raid_empties_the_stores_at_once():
  for use in (lambda w: w.call('trade_sell_stores', 1), lambda w: w.call('trade_use_stores', HOME, IDS['itm_wool'], 500, 1)):
    w = world(); v = farm(w); w.ps[v][35] = 2; use(w)
    assert w.r[0] == 0 and w.q[Q25, 6000 + v - V0] == 0

def test_raid_is_noticed_the_same_day():
  w = world(); v = farm(w); w.ps[v][35] = 2; w.hours = 240 + 24; w.call('trade_daily_events')
  w.ps[v][35] = 0; w.call('trade_sell_stores', 0); assert w.r[0] == 0

def test_lost_land_has_no_stores():
  w = world(); v = farm(w); w.q[Q27, 2000 + v - P('town_1_1')] = 0; w.ps[v][7] = -1
  w.call('trade_sell_stores', 1); assert w.r[0] == 0

def test_sales_give_reputation_up_to_the_daily_limit():
  w = world(); w.ps[HOME][250 + IRON - IDS['itm_spice']] = 2000
  sell(w); assert w.q[Q25, 101] > 0
  for _ in range(60): sell(w)
  assert w.q[Q25, 101] <= 300

def test_buying_back_gives_nothing():
  for mode in (0, 1):
    w = world(); w.ps[HOME][250 + IRON - IDS['itm_spice']] = 2000
    sell(w); once = w.q[Q25, 101]
    for _ in range(20): buy(w, mode); sell(w)
    assert w.q[Q25, 101] <= once, (mode, once, w.q[Q25, 101])

def test_returned_purchase_leaves_no_debt():
  w = world(); slot = 250 + IRON - IDS['itm_spice']; w.ps[HOME][slot] = 2000
  buy(w); sell(w, 1); assert w.q[Q25, 101] == 0
  sell(w); got = w.q[Q25, 101]
  x = world(); x.ps[HOME][slot] = 2000; sell(x); assert got == x.q[Q25, 101]

def test_guild_loan_and_alliance():
  w = world(3); w.ps[HOME][137] = 1; w.pick('trade_town', 'trade_found')
  at(w, BRANCH); w.ps[BRANCH][26] = 30; w.pick('trade_town', 'trade_branch')
  w.g['$g_house_children'] = 2; w.q[Q27, 120] = 2; w.q[Q27, 121] = 1
  w.pick('trade_town', 'trade_manager'); w.pick('trade_town', 'trade_monopoly')
  w.call('trade_get_guild'); assert w.r[0] == 4 * 15 + 40 + 60 + 150
  lord = w.ps[BRANCH][7]; w.ts[lord, 2] = 2; w.ts[lord, 8] = -1
  left = w.gold; w.pick('trade_town', 'trade_lend_5000')
  assert left - w.gold == 5000 and w.q[Q25, 131] == 6000
  w.pick('trade_ledger', 'trade_alliance'); assert w.q[Q25, 115] == 1 and w.q[Q25, 113] == 0
  w.wars.add(1000 + BRANCH); w.call('trade_drop_houses')
  assert not [k for k, v in w.q.items() if v and 1000 <= k[1] < 1400]


if __name__ == '__main__':
  bad = 0
  for name, test in sorted(globals().items()):
    if name.startswith('test_'):
      try: test(); print('ok  ', name)
      except (Exception, SystemExit): bad += 1; print('FAIL', name, traceback.format_exc().strip().split('\n')[-1])
  sys.exit(1 if bad else 0)
