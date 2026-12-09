"""Independent answer key for CardWise, written from issuer terms (Dec 8, 2026),
NOT from cards.json. Compares against what the live page rendered.

Usage: python3 oracle.py run.json
"""
import json, sys
from collections import Counter

# ---- Card facts (from issuer product pages) ----
NAME = {
 'csr':'Chase Sapphire Reserve','csp':'Chase Sapphire Preferred','cfu':'Chase Freedom Unlimited',
 'cff':'Chase Freedom Flex','prime':'Chase Prime Visa','plat':'Amex Platinum Card','gold':'Amex Gold Card',
 'bcp':'Amex Blue Cash Preferred','sp':'Citi Strata Premier','se':'Citi Strata Elite','dc':'Citi Double Cash',
 'costco':'Citi Costco Anywhere Visa','vx':'Capital One Venture X','venture':'Capital One Venture',
 'savor':'Capital One Savor','dit':'Discover it Cash Back','dchrome':'Discover it Chrome','dmiles':'Discover it Miles'}
NET = {'csr':'Visa','csp':'Visa','cfu':'Visa','cff':'Mastercard','prime':'Visa','plat':'Amex','gold':'Amex','bcp':'Amex',
       'sp':'Mastercard','se':'Mastercard','dc':'Mastercard','costco':'Visa','vx':'Visa','venture':'Visa','savor':'Mastercard',
       'dit':'Discover','dchrome':'Discover','dmiles':'Discover'}
FEE = {'csr':795,'csp':95,'cfu':0,'cff':0,'prime':0,'plat':895,'gold':325,'bcp':95,'sp':95,'se':595,'dc':0,'costco':0,
       'vx':395,'venture':95,'savor':0,'dit':0,'dchrome':0,'dmiles':0}
CPP = {'csr':1.7,'csp':1.7,'cfu':1.7,'cff':1.7,'plat':1.7,'gold':1.7,'sp':1.6,'se':1.6,'dc':1.6,'vx':1.7,'venture':1.7}
CASH = {'prime','bcp','costco','savor','dit','dchrome','dmiles'}
PORTAL = {'csr':'Chase Travel','csp':'Chase Travel','cfu':'Chase Travel','cff':'Chase Travel','prime':'Chase Travel',
          'plat':'Amex Travel','gold':'Amex Travel','bcp':'Amex Travel','sp':'Citi Travel','se':'Citi Travel','dc':'Citi Travel',
          'costco':'Citi Travel','vx':'Capital One Travel','venture':'Capital One Travel','savor':'Capital One Travel',
          'dit':'Capital One Travel','dchrome':'Capital One Travel','dmiles':'Capital One Travel'}
# Independent rule: which CardWise categories a merchant code may map to.
MCC_ALLOWED = {5300:{'wholesale'},5310:{'superstore'},5311:{'dept'},5411:{'grocery'},5812:{'dining'},5814:{'dining'},
 5541:{'gas'},5542:{'gas'},5552:{'ev'},5912:{'drugstore'},4899:{'streaming','utilities'},5815:{'streaming'},
 7832:{'entertainment'},7922:{'entertainment'},7996:{'entertainment'},7929:{'entertainment'},
 4121:{'transit'},4111:{'transit'},4112:{'transit'},4131:{'transit'},4784:{'transit'},7523:{'transit'},
 4511:{'airline'},7011:{'hotel'},7512:{'car'},4722:{'travel'},4411:{'travel'},
 5999:{'online','general'},5942:{'online','general'},5964:{'online','general'},4900:{'utilities'},4814:{'utilities'}}
# Spot checks that must hold regardless of code
MUST = {'walmart':'superstore','target':'superstore','costco':'wholesale','sams':'wholesale','bjs':'wholesale',
        'costcogas':'gas','wholefoods':'grocery','amazonfresh':'grocery','mcdonalds':'dining','xfinity':'utilities',
        'netflix':'streaming','airbnb':'travel','vrbo':'travel','amazon':'online'}
BRAND = {'costco':'costco','costcogas':'costco','amazon':'amazon','amazonfresh':'amazon','audible':'amazon','primevideo':'amazon',
         'amazonpharmacy':'amazon','wholefoods':'wholefoods','airbnb':'airbnb','vrbo':'vrbo','lyft':'lyft'}
VISA_ONLY = {'costco','costcogas'}
BOOKABLE = {'airline','hotel','car'}
TRAVEL = {'airline','hotel','car','travel','transit'}
# Rotating 5% categories by quarter, from the issuers' announcements (kept separately from cards.json).
import datetime, os
ORACLE_CAL = {
    '2026Q4': ({'grocery','dining'}, {'entertainment','dining','utilities'}),
    '2027Q1': ({'grocery','streaming'}, {'dept'}),
}
_today = datetime.date.today()
QKEY = f"{_today.year}Q{(_today.month - 1) // 3 + 1}"
if QKEY in ORACLE_CAL:
    FF_Q4, DISC_Q4 = ORACLE_CAL[QKEY]
else:  # quarter not in the answer key yet: fall back to cards.json and say so
    _cj = json.load(open(os.path.join(os.path.dirname(__file__), '..', 'cards.json')))
    _q = lambda c: set(_cj['calendars'][c]['quarters'].get(QKEY, {}).get('cats', []))
    FF_Q4, DISC_Q4 = _q('chase-freedom'), _q('discover-it')
    print(f"note: {QKEY} rotating categories not in tests/oracle.py ORACLE_CAL; using cards.json for them")

def rate(card, cat, brand, portal, online=False, night=False, ff=FF_Q4, disc=DISC_Q4):
    """portal: True = booked on the card's own issuer travel site (only for bookable cats)."""
    c = cat
    if card == 'csr':
        if portal: return 8
        if c in ('airline','hotel'): return 4
        if brand == 'lyft': return 5          # through Sep 30, 2027
        if c == 'dining': return 3
        return 1
    if card == 'csp':
        if portal: return 5
        if brand == 'lyft': return 5
        if c == 'dining': return 3
        if c in ('gas','ev'): return 3
        if brand in ('airbnb','vrbo'): return 3
        if c == 'streaming': return 3
        if c == 'grocery': return 3 if online else 1
        if c in TRAVEL: return 2
        return 1
    if card == 'cfu':
        if portal: return 5
        if c in ('dining','drugstore'): return 3
        return 1.5
    if card == 'cff':
        base = 5 if portal else 3 if c in ('dining','drugstore') else 1
        return base + 4 if c in ff else base   # quarterly 4x stacks (1 + 2 + 4 = 7 on dining)
    if card == 'prime':
        if brand in ('amazon','wholefoods'): return 5
        if portal: return 5
        if c in ('dining','gas','transit'): return 2
        return 1
    if card == 'plat':
        if c == 'airline': return 5          # direct or Amex Travel
        if c == 'hotel' and portal: return 5 # prepaid hotels via Amex Travel
        return 1
    if card == 'gold':
        if c == 'hotel' and portal: return 5
        if c in ('dining','grocery'): return 4
        if c == 'airline': return 3          # direct or Amex Travel
        if portal: return 2                  # other Amex Travel bookings (e.g. cars)
        return 1
    if card == 'bcp':
        if c in ('grocery','streaming'): return 6
        if c in ('gas','transit'): return 3
        return 1
    if card == 'sp':
        if c in ('hotel','car') and portal: return 10
        if c in ('airline','hotel','dining','grocery','gas','ev'): return 3
        return 1
    if card == 'se':
        if c in ('hotel','car') and portal: return 12
        if c == 'airline' and portal: return 6
        if c == 'dining': return 6 if night else 3
        return 1.5
    if card == 'dc':
        if c in ('hotel','car') and portal: return 5
        return 2
    if card == 'costco':
        if c == 'gas' and brand == 'costco': return 5
        if c in ('gas','ev'): return 4
        if c == 'dining': return 3
        if c in ('airline','hotel','car','travel'): return 3
        if brand == 'costco': return 2
        return 1
    if card == 'vx':
        if c in ('hotel','car') and portal: return 10
        if c == 'airline' and portal: return 5
        return 2
    if card == 'venture':
        if c in ('hotel','car') and portal: return 5
        return 2
    if card == 'savor':
        if c in ('hotel','car') and portal: return 5
        if c in ('dining','entertainment','streaming','grocery'): return 3
        return 1
    if card == 'dit':
        r = 5 if (c in ('hotel','car') and portal) else 1
        return max(r, 5) if c in disc else r
    if card == 'dchrome':
        if c in ('hotel','car') and portal: return 5
        if c in ('gas','dining'): return 2
        return 1
    if card == 'dmiles':
        return 1.5
    raise KeyError(card)

def value(card, r, amt=100):
    return round(r * (1 if card in CASH else CPP[card]) / 100 * amt, 2)

def expected_rows(mid, cat, scen):
    brand = BRAND.get(mid)
    ff = set() if scen.get('ff_off') else FF_Q4
    disc = set() if scen.get('disc_off') else DISC_Q4
    kw = dict(online=scen.get('online', False), night=scen.get('night', False), ff=ff, disc=disc)
    rows = []
    for card in NAME:
        if mid in VISA_ONLY and NET[card] != 'Visa':
            rows.append(dict(card=card, via=None, rate=None, out=True)); continue
        d = rate(card, cat, brand, False, **kw)
        if cat in BOOKABLE:
            if not scen['portal']:
                rows.append(dict(card=card, via='Book direct', rate=d, out=False)); continue
            p = rate(card, cat, brand, True, **kw)
            if p == d: rows.append(dict(card=card, via='Book direct', rate=d, out=False))
            else:
                rows.append(dict(card=card, via='Book through ' + PORTAL[card], rate=p, out=False))
                rows.append(dict(card=card, via='Book direct', rate=d, out=False))
        else:
            rows.append(dict(card=card, via=None, rate=d, out=False))
    for r in rows: r['value'] = None if r['out'] else value(r['card'], r['rate'])
    return rows

def parse_rate(s):
    s = s.strip()
    return float(s.rstrip('x%')) if s not in ('—','') else None

def main(path):
    res = json.load(open(path))
    BYNAME = {v: k for k, v in NAME.items()}
    scen_defs = {
        'default': dict(portal=True),
        'not-activated': dict(portal=True, ff_off=True, disc_off=True),
        'portal-off': dict(portal=False),
        'online-grocery': dict(portal=True, online=True),
        'citi-night': dict(portal=True, night=True),
    }
    fails, checks = [], 0
    for sname, sdef in scen_defs.items():
        for mid, got in res[sname].items():
            checks += 1
            allowed = MCC_ALLOWED.get(got['mcc'], {'general'})
            if got['cat'] not in allowed:
                fails.append(f"[{sname}] {mid}: MCC {got['mcc']} filed under '{got['cat']}', allowed {sorted(allowed)}")
            if mid in MUST and got['cat'] != MUST[mid]:
                fails.append(f"[{sname}] {mid}: filed under '{got['cat']}', must be '{MUST[mid]}'")
            exp = expected_rows(mid, got['cat'], sdef)
            g = [dict(card=BYNAME.get(r['card'], r['card']), via=r['via'], rate=parse_rate(r['earns']), out=r['out'],
                      value=None if r['out'] else float(r['value'].lstrip('$'))) for r in got['rows']]
            # 1) Same set of rows (card, where-to-book, rate)
            key = lambda r: (r['card'], r['via'], r['rate'], r['out'])
            ce, cg = Counter(map(key, exp)), Counter(map(key, g))
            checks += 1
            if ce != cg:
                fails.append(f"[{sname}] {mid}: rows differ\n    missing (expected but not shown): {sorted(ce - cg, key=str)}\n    unexpected (shown but not expected): {sorted(cg - ce, key=str)}")
            # 2) Values = rate x point value x $100
            for r in g:
                if r['out']: continue
                checks += 1
                ev = value(r['card'], r['rate'])
                if abs(ev - r['value']) > 0.005:
                    fails.append(f"[{sname}] {mid}: {r['card']} value {r['value']} != expected {ev}")
            # 3) Ordering: excluded cards last; value descending; ties -> direct before travel site, then lower fee
            def sortkey(r):
                return (r['out'], -(r['value'] or 0), 0 if (r['via'] in (None, 'Book direct')) else 1, FEE[r['card']])
            checks += 1
            for a, b in zip(g, g[1:]):
                ka, kb = sortkey(a), sortkey(b)
                if ka > kb:
                    fails.append(f"[{sname}] {mid}: order wrong — {a['card']} ({a['via']}, ${a['value']}) ranked above {b['card']} ({b['via']}, ${b['value']})")
                    break
            # 4) Winner panel matches first row
            checks += 1
            first = g[0]
            if not first['out'] and got['win'] != NAME[first['card']]:
                fails.append(f"[{sname}] {mid}: winner panel shows {got['win']} but top row is {NAME[first['card']]}")
    print(f"{checks} checks across {sum(len(res[s]) for s in scen_defs)} merchant scenarios")
    if fails:
        print(f"{len(fails)} FAILURES:"); print("\n".join(fails))
    else:
        print("ALL PASS")
    return 1 if fails else 0

if __name__ == '__main__':
    sys.exit(main(sys.argv[1]))
