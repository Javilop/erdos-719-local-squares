"""Separate tally of the 32 local comparisons for n=18..21.
Adapted from our checks of 16..17, expanded with the new identities.
Raw multiplier files only. No imports from the article repositories.
"""
from itertools import permutations, combinations as sets
from pathlib import Path
from math import comb as C, prod
from fractions import Fraction as Q
from itertools import product, combinations as subsets, combinations_with_replacement as multis
from collections import Counter
import json

if not __debug__:
    raise SystemExit("use ordinary Python with assertions enabled")

def check(good, reason):
    if not good:
        raise ValueError(reason)


def cyclic(n):
    a,b,c = ((n+2-i)//3 for i in range(3))
    return a*b*c + C(a,2)*b + C(b,2)*c + C(c,2)*a


def orbit_min(n, r):
    # A cycle and a transposition generate all permutations. Traverse
    # their directed orbits in increasing seed order. Each action consists
    # of two disjoint half-mask lookups.
    labels = list(sets(range(n),r))
    k = len(labels)//2
    low = (1<<k)-1
    def action(perm):
        bits = [1<<labels.index(tuple(sorted(perm[x] for x in t))) for t in labels]
        check(sorted(bits)==[1<<i for i in range(2*k)], 'permutation')
        def lifted(bs):
            table = [0]
            for b in bs:
                table += [x|b for x in table]
            return table
        return lifted(bits[:k]),lifted(bits[k:])
    a,b = action([1,0,*range(2,n)])
    c,d = action([*range(1,n),0])
    rep = [-1] * (1<<(2*k))
    for seed in range(len(rep)):
        if rep[seed]>=0:
            continue
        rep[seed] = seed
        todo = [seed]
        while todo:
            x = todo.pop()
            i,j = x&low,x>>k
            for y in (a[i]|b[j],c[i]|d[j]):
                if rep[y]==-1:
                    rep[y] = seed
                    todo.append(y)
                else:
                    check(rep[y]==seed,'orbits intersect')
    return rep


def gram(forms):
    # Store a weighted Gram matrix per root type. Distinct tags 9 and
    # 3 for pairs, 10+j for four-sets with j holes.
    out = {k:[[0]*d for _ in range(d)] for k,d in
           [(3,3),(9,9)]+[(10+j,64) for j in range(5)]}
    for c,kind,k,vec in forms:
        check(type(c) is int and c>0 and type(k) is int and
              type(vec) is list and all(type(x) is int for x in vec),'bad square')
        if kind=='pair':
            check(k in (3,9),'pair type')
        else:
            check(kind=='quad' and k in range(5),'quad type')
            k += 10
        g = out[k]
        check(len(g)==len(vec),'dimension')
        for row,x in zip(g,vec):
            if x:
                for j,y in enumerate(vec):
                    row[j] += c*x*y
    return out


def root_cost(v,g,flags,quads):
    a,b = g[9],g[3]
    cost = 0
    for root in flags:
        # Among the six lexicographic pairs of a four-set, i and 5-i
        # are complementary. Add equal pairs once, unequal ones twice.
        for i,(u,p,s) in enumerate(root):
            cost += a[u][u]+s*s*b[p][p]
            for j in range(i):
                w,q,t = root[j]
                cost += (a[u][w]+s*t*b[p][q])*(v-4)*(v-5 if i+j==5 else 1)
    cost *= 2
    for k,i,j in quads:
        d = g[10+k]
        cost += d[i][i]+d[j][j]+2*(v-5)*d[i][j]
    return cost


def unique(items):
    assert len(items)==len(dict(items))
    return dict(items)

def weights(v):
    assert all(type(x)==int for x in v.values())
    def parse(s):
        name,*idx=s.split(':')
        return (name,)+tuple(map(int,idx))
    return Counter({parse(key):x for key,x in v.items()})

def all_six():
    # Orbit-invariant data. Each row has six links, 15 pair roots
    # (six extensions apiece), and lists of ordered quadruple roots.
    sixpts = range(6)
    pos = {t:1<<i for i,t in enumerate(sets(sixpts,3))}
    def bit(*t):
        return pos[tuple(sorted(t))]
    sub = [(q,sum(pos[t] for t in sets(q,3))) for q in sets(sixpts,4)]
    five = orbit_min(5,3)
    allsix = orbit_min(6,3)
    reps = [m for m,x in enumerate(allsix) if m==x]
    check(len(set(five))==34 and len(reps)==2136,'orbit counts')
    rows = []
    for m in reps:
        def h(*t):
            return int(bool(m & bit(*t)))
        # Six-point incidences from the 15 counts of holes per four-set.
        counts={q:(m&mask).bit_count() for q,mask in sub}
        costs=[]
        for f in pos:
            j=h(*f)
            outside=sorted(d-j for q,d in counts.items() if set(f)<=set(q))
            costs.append(('n3',j,*outside))
        for p in sets(sixpts,2):
            costs.append(('n4',sum(h(*p,t) for t in sixpts if t not in p)))
        for u in sets(sixpts,5):
            costs.append(('f5',five[sum(h(*f)<<i for i,f in enumerate(sets(u,3)))]))
        for q,d in counts.items():
            if d: continue
            types=sorted(sum(counts[tuple(sorted((*f,x)))]==0
                         for f in sets(q,3)) for x in set(sixpts)-set(q))
            assert 3 not in types
            costs.append(('sig',*types))
        flags = []
        for a,b in sets(sixpts,2):
            # Codes 0..8: symmetric. Antisymmetric code/sign in parallel.
            root = []
            for x,y in sets([i for i in sixpts if i not in (a,b)],2):
                k = h(a,b,x)+h(a,b,y)
                u,v = h(a,x,y),h(b,x,y)
                root.append((3*k+u+v,k,u-v))
            flags.append(root)
        quads = []
        for q,_ in sub:
            x,y = sorted(set(sixpts)-set(q))
            first = [a for a in q if m & pos[tuple(i for i in q if i!=a)]]
            last = [a for a in q if a not in first]
            for p in permutations(first):
                for t in permutations(last):
                    s = list(sets(p+t,2))
                    i = sum(h(a,b,x)<<k for k,(a,b) in enumerate(s))
                    j = sum(h(a,b,y)<<k for k,(a,b) in enumerate(s))
                    quads.append((len(p),i,j))
        rows.append((m,costs,flags,quads))
    return rows, five


def partial():
    # 18-point partial design. Triple ownership also identifies the
    # unique outside point for each covered face of a non-block.
    block_list=[(1,2,4),(3,7,12),(1,5,6),(2,6,10),(2,8,13),(2,5,15),
            (2,7,11),(1,7,15),(1,8,9),(2,9,12),(1,12,16)]
    blocks={frozenset((i+t)%18 for i in [0,*b])
            for t in range(18) for b in block_list}
    tip={}
    for b in blocks:
        for x in b:
            f=b-{x}
            assert f not in tip
            tip[f]=x
    assert len(blocks)==198 and len(tip)==792
    covered=Counter()
    for b in sets(range(18),4):
        b=frozenset(b)
        if b in blocks:continue
        tips=[tip[b-{x}] for x in b if b-{x} in tip]
        assert len(tips)==len(set(tips)) and b.isdisjoint(tips)
        covered[len(tips)]+=1
    assert covered=={4:2538,3:288,2:36}
    print('partial design',len(blocks),len(tip),covered)
    return covered


def reward(n,a,prof):
    def success(N,ss):
        return prod(Q(max(0,N-3-c-i),N-4-i) for i,c in enumerate(sorted(ss,reverse=True)))
    if a==18 and n>18:
        saved=sum(Q(m,C(4,j))*sum(success(18,sub) for sub in sets(prof,j))
                  for j,m in covered.items())
        return 198/(3060-saved)
    q=16 if a<19 else 20
    N=max(a,q)
    return 1/(q-3-(q-4)*success(N,prof)+Q((N-q)*(sum(prof)-4),N-4))


def recompute(n,a):
    h,b=n-3,n-a
    parent=Path(__file__).resolve().parent
    folder=parent/'earlier'/str(n) if n < 20 else parent.parent/'data'
    name=('' if n<20 else f'n{n}-')+f'a{a}.json'
    data=json.loads((folder/name).read_text(),object_pairs_hook=unique)
    assert data.get('order',n)==n and data['active']==a
    w=weights(data['weights'])
    cap=[{18:38,19:46,20:53,21:62}[n]];cap.append(cap[0]+22)
    base=10**(7 if n<20 else 15)
    L=base*C(h,2)
    do_six=n!=18 or a>=16
    assert all(v>=0 for (k,*_),v in w.items() if k in ['cap','bound','mint','maxt','spread'])
    assert do_six or all(k not in ['rank','mint','maxt','n3','sig'] for (k,*_) in w)
    sp={(c,j):v for (k,*ids),v in w.items() if k=='spread' for c,j in [ids]}
    assert all(v>=0 and 0<=j<h-c and c>0 for (c,j),v in sp.items())
    win={}
    def give(key,score,witness):
        if key not in win or score<win[key][0]:
            win[key]=(score,witness)
    if do_six:
        forms=[]
        for row in data.get('forms',[]):
            if len(row)>10: forms.append((row[0],'quad',row[1],row[2:]))
            else: forms.append((row[0],'pair',len(row)-1,row[1:]))
        g=gram(forms)
        for m,costs,flags,quads in rows:
            val=sum(w[t] for t in costs)
            if forms: val-=root_cost(n,g,flags,quads)
            give('U',val,m)
        for ranks in multis((0,1,2,4),n-4):
            d=sum(ranks)
            if n>18 and ranks.count(0)<b:continue
            if not (4<=d<=4*(a-4)):continue
            val=-w['rank',d]-sum(w['sig',u,v] for u,v in sets(ranks,2))
            val+=sum(w['mint',d,t] for t in range(1,ranks.count(4)+1))
            val-=sum(w['maxt',d,t] for t in range(1,n-3-ranks.count(0)))
            give('Z',val,ranks)
    # Pairs and vertices. Generate four bins in order
    # unmarked-complete, marked-complete, unmarked-hole, marked-hole.
    for r in range(min(b,2)+1):
        U,V=a-2+r,b-r
        for x,y in product(range(U+1),range(V+1)):
            t=x+y
            if n==18:
                total=(n-2-t)*w["pairG",t]+t*w["pairX",t]+(4*cap[0]+44*r+(n-4)*t)*w["cap",t]
            else:
                total=sum((q-s)*w["pairG",r,t,c]+s*w["pairX",r,t,c]
                          for c,(q,s) in enumerate([(U,x),(V,y)]))
                total+=(4*cap[0]+44*r+(n-4)*t)*w["bound",r,t]
                total+=sum(C(t,i)*C(n-2-t,4-i)*w["n4",i] for i in range(5))
            bins=[U-x,V-y,x,y]
            for sample in multis(range(4),3):
                i,j=sample.count(2),sample.count(3)
                total+=w["pair",r,sample.count(1)+j,i,j]*prod(
                    C(limit,sample.count(o)) for o,limit in enumerate(bins))
            give("P"+str(r),-total,(x,y))
    for c in range(min(b,1)+1):
        U,V=a-1+c,b-c
        for m in product(range(C(U,2)+1),range(U*V+1),range(C(V,2)+1)):
            if sum(m)>cap[c]:continue
            val=-C(h,2)*sum(w['degree',c,i]*x for i,x in enumerate(m))
            for i,j in multis(range(3),2):
                count=m[i]*(m[j]-(i==j))//(1+(i==j))
                val-=(n-4)*count*w['stars',c,i,j]
            give('V'+str(c),val,m)
    # Five-set via four-set hole counts. Set bits mean holes.
    f5=list(subsets(range(5),3))
    q5=list(subsets(range(5),4))
    for m in range(1<<10):
        holes=[f for j,f in enumerate(f5) if m>>j&1]
        marks4={q:sum(set(f)<=set(q) for f in holes) for q in q5}
        z=list(marks4.values()).count(0)
        fixed=base*len(holes)+w['F',]*z-(n-5)*w['f5',five[m]]
        for f in f5:
            J=int(f in holes)
            I=sorted(val-J for q,val in marks4.items() if set(f)<=set(q))
            fixed+=w['extend',J,*I]
        for j in range(min(b,5)+1):
            # Mark the final j points.
            mark=lambda x:int(x>=5-j)
            if any(not l and any(map(mark,q)) for q,l in marks4.items()):continue
            value=fixed
            for q,l in marks4.items():
                r=sum(map(mark,q))
                value+=w['cons',r,l]*(b-r if r==j else 4-r-a)
            for f in holes:
                for x in f:
                    c=mark(x)
                    value+=w['degree',c,sum(map(mark,f))-c]
            for f,g in subsets(holes,2):
                centres=set(f)&set(g)
                for x in centres:
                    c=mark(x)
                    u,v=sorted(sum(map(mark,p))-c for p in (f,g))
                    value+=w['stars',c,u,v]*(n-4 if len(centres)==1 else 1)
            for p in subsets(range(5),2):
                r=sum(map(mark,p))
                hits=[sum(map(mark,t))-r for t in holes if set(p)<=set(t)]
                value+=w['pair',r,j-r,hits.count(0),hits.count(1)]
            give('G'+str(j),value,m)
    # Outside marks contributing in degree profiles.
    degrees=[0]+list(range(2,a-2))
    suffix={(c,t):sum(v for (d,j),v in sp.items() if d==c and t<=j)
            for c in degrees for t in range(h+1)}
    for J in range(2):
        for t in product(range(J,J+h+1),repeat=3):
            s=sum(t)
            code="pairX" if J else "pairG"
            for j in range(1 if n==18 else min(3,b)+1):
                colours=[0]*(3-j)+[1]*j
                if n==18: raw=sum(w[code,i]+s*w["cap",i] for i in t)
                else: raw=sum(w[code,j-c,i,c]+s*w["bound",j-c,i] for i,c in zip(t,colours))
                if J:
                    give('T',raw+w['star3',1,-1,s-3],(t,-1,j))
                    continue
                for c in ([0] if j else degrees):
                    if max(t)<=h-c<=s:
                        score=raw+w['star3',0,c,s]-c*(w['C',c]+sum(suffix[c,q] for q in t))
                        give('T',score,(t,c,j))
        for ranks in multis(range(4),h):
            c=-1 if J else ranks.count(0)
            if J==0 and c not in degrees:continue
            total=w['star3',J,c,sum(ranks)]
            total+=sum(w['extend',J,*pair] for pair in subsets(ranks,2))
            if do_six:total+=sum(w['n3',J,*trio] for trio in subsets(ranks,3))
            give('Y',-total,ranks)
    for prof in multis(degrees[1:],4):
        d=sum(prof)-4
        val=int(3*L*reward(n,a,prof))-(n-4)*w['F',]
        val+=sum(w['C',c] for c in prof)
        val+=sum(suffix[prof[i],h-prof[j]] for i,j in product(range(4),repeat=2) if i!=j)
        val+=w['rank',d]
        val+=sum(w['maxt',d,t] for t in range(1,max(prof)))
        val-=sum(w['mint',d,t] for t in range(1,min(prof)))
        give('B',val,prof)
    result=[]
    for r,key in [(5,'G'),(1,'V'),(2,'P')]:
        result.append(sum(C(a,r-j)*C(b,j)*win[key+str(j)][0] for j in range(min(b,r)+1)))
    result.append(C(n,3)*(win['T'][0]+win['Y'][0]))
    result.append(C(n,4)*min(0,win['B'][0]+win.get('Z',(0,))[0]))
    result.append(C(n,6)*win.get("U",(0,))[0])
    target=(C(n,3)-cyclic(n)-1)*L
    got={k:s for k,(s,_) in win.items()}
    if data['minima']!=got:
        raise ValueError(f"{n}/{a} minima disagree")
    if data['lower']!=sum(result) or sum(result)<=target:
        raise ValueError(f"{n}/{a} comparison failed")
    print(n,a,result,'=',sum(result),'slack',sum(result)-target,flush=True)
    return win

if __name__=="__main__":
    covered=partial()
    rows,five=all_six()
    for n in range(18,22):
        for a in range(12+int(n>=20),n+1):
            recompute(n,a)
    print("PASS 32 lower bounds and every reported local minimum")
