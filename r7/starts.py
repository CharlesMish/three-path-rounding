"""Enumerate provisional starts on selected complete graphs. No initial count window."""
from collections import Counter
from itertools import product
from fractions import Fraction as F
from compare import check,load,paths
from unified import on_example,solve_normalized
if not __debug__:raise RuntimeError('Enable assertions')

def exercise(o):
    E=dict(enumerate(o['edges']))
    D,d=o['D'],o['d']
    sources=[list(paths(E,o['source'],t)) for t in o['sinks']]
    ans=Counter()
    for trio in product(*sources):
        ans['triples']+=1
        use=Counter(i for p in trio for i in p)
        bad=[i for i,(a,b,x) in E.items() if abs((D*use[i]+(d-D)*(i in trio[2]))-x)>D]
        if not bad:
            ans['valid']+=1
            continue
        if not all(use[i]==1 and i in trio[2] and D+d<E[i][2]<=2*D for i in bad):
            continue
        ans['tested']+=1
        ps,err,trace=on_example(o,trio)
        assert check(o,ps)==err*D<=D
        assert trace[0]['pivot'] in bad
        if d<=4: assert len(trace)==1 and trace[0]['kind']!='two'
        ans[trace[0]['kind']]+=1
        ans['needed_later']+=int(len(trace)>1)
    return ans

def thresholds():
    # Custom starts at or around 1+r and 2. A valid injected count is allowed
    # to start on exactly 2 under the broader r2 invariant.
    r=F(1,2)
    for a in (1+r,1+r+F(1,2**70),F(8,5),2-F(1,2**70),F(2)):
        x=(a-r)/2
        E=dict(enumerate([('s','v',a),('v','A',x),('v','B',x),('v','Q',r),
                          ('s','A',1-x),('s','B',1-x)]))
        init=[[4],[5],[0,3]]
        ps,err,trace=solve_normalized(E,'s',list('ABQ'),r,init)
        assert bool(trace)==(a>1+r) and err<=1
        print('custom x',a,'initial red alone','rounds',len(trace),'error',err)
    # A perturbed Appendix A family with no shared denominator assumption.
    for r in (F(1,2**70+1),F(1,11),F(5,8),1-F(1,2**70+1)):
        e=min(r/5,(1-r)/3)
        refs=[1-2*e,e,1+r+e,r+3*e,1-2*e,1-2*e,r-e,4*e,1+e,r-4*e,2*e,1-e,4*e]
        o=load('both_need_lift.json')
        E={i:(a,b,refs[i]) for i,(a,b,x) in enumerate(o['edges'])}
        ps,err,trace=solve_normalized(E,'s',list('ABQ'),r,o['initial'])
        assert trace[0]['kind']=='two' and err==1-e
        print('sharp family r',r,'epsilon',e,'error',err)

def main():
    totals=Counter()
    for name in ['cutoff_five','early_anchor','full_loss','spill_twice','two_returns',
                 'split_four','both_need_lift']:
        o=load(('' if name in ['both_need_lift','split_four'] else 'previous/examples/')+name+'.json')
        counts=exercise(o)
        print(name,dict(sorted(counts.items())))
        totals.update(counts)
    print('total',dict(sorted(totals.items())))
    thresholds()
if __name__=='__main__':main()
