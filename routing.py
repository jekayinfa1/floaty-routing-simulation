"""Finite illustrative comparison only. No product code or model traffic. Python 3.9+."""
from collections import Counter
from itertools import product
from csv import writer
from pathlib import Path

# All rows expose the same model name. A2 represents configuration drift under identifier A.
A=('A',1)
B=('B',1)
A2=('A',2)
modes=('fixed','auto')
catalogs={'unchanged':[A,B], 'reversed':[B,A], 'B only':[B], 'A changed':[A2,B],
          'A duplicated':[A,A,B], 'empty':[]}
# Manual oracle frozen for each state in (fixed A, automatic with B preferred) order.
oracle={'unchanged':(A,B), 'reversed':(A,B), 'B only':(None,B),
        'A changed':(None,B), 'A duplicated':(None,None), 'empty':(None,None)}
def choose(policy,mode,options):
    if policy=='first':
        return next(iter(options),None)
    if policy=='bound' and len(set(p[0] for p in options))!=len(options):
        return None
    for wanted in ([A] if mode=='fixed' else [B,A]):
        for entry in options:
            if (entry[0]==wanted[0] if policy=='id' else entry==wanted):
                return entry
    return None

def trace(policy,mode,options,response,retry):
    picked=choose(policy,mode,options)
    if picked is None:
        return []
    if retry and response=='unknown':
        return [picked,picked]
    return [picked]

def label(p):
    return '-' if p is None else ''.join(map(str,p))
totals={}
rows=[['policy','retry_unknown','mode','catalog','response','expected_first','observed_sequence','first_mismatch','replay']]
for policy,retry in product(('first','id','bound'),(False,True)):
    counts=Counter()
    for mode,key in product(modes,catalogs):
        expected=oracle[key][modes.index(mode)]
        picked=choose(policy,mode,catalogs[key])
        counts['agreement']+=int(picked==expected)
        counts['dispatch']+=int(picked is not None)
        counts['bad_send']+=int(picked is not None and expected is None)
        counts['wrong_choice']+=int(expected is not None and picked is not None and picked!=expected)
        counts['false_block']+=int(picked is None and expected is not None)
        for response in ('ok','rejected','unknown'):
            calls=trace(policy,mode,catalogs[key],response,retry)
            bad=int(picked!=expected)
            repeat=int(len(calls)>1)
            counts['replay']+=repeat
            counts['conform']+=int(not bad and not repeat)
            rows.append([policy,int(retry),mode,key,response,label(expected),' '.join(map(label,calls)) or '-',bad,repeat])
    totals[policy,retry]=counts
    print(policy,retry,dict(counts))
assert len(rows)==217
assert [totals[p]['agreement'] for p in totals]==[5,5,9,9,12,12]
assert [totals[p]['conform'] for p in totals]==[15,12,27,21,36,30]
with (Path(__file__).parent/'routing-results.csv').open('w',newline='') as out:
    writer(out).writerows(rows)
