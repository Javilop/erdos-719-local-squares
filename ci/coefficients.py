"""Compare the local generators to integer coefficient vectors, without price data.

A coordinate is one complete tuple (type, indices). The empty tuple
records the constant term. Neither zero prices nor equal prices can hide
a discrepancy. The independent square expansion is in identities.py.
"""
from collections import Counter
from fractions import Fraction
from itertools import combinations as sets, combinations_with_replacement as bags
from itertools import permutations, product, zip_longest
from math import comb as C, prod

import check
import squares


class Form:
    """A sparse affine form. No evaluation at a chosen vector of prices."""
    def __init__(self, data):
        self.data = data

    def add(self, other, sign):
        out = self.data.copy()
        if type(other) is int:
            out[()] = out.get((), 0) + sign*other
        else:
            for k, v in other.data.items():
                out[k] = out.get(k, 0) + sign*v
        return Form(out)

    def __add__(self, other):
        return self.add(other, 1)

    __radd__ = __add__

    def __neg__(self):
        return self * (-1)

    def __sub__(self, other):
        return self.add(other, -1)

    def __rsub__(self, other):
        return (-self) + other

    def __mul__(self, factor):
        if type(factor) is not int:
            raise TypeError("not a linear product")
        return Form({k: factor*v for k,v in self.data.items()})

    __rmul__ = __mul__


def variable(*key):
    return Form({key: 1})


def clean(d):
    return {k:v for k,v in d.items() if v}


def compare(label, producer, model):
    total = 0
    for i, (f, expected) in enumerate(zip_longest(producer, model)):
        if f is None or expected is None:
            raise ValueError((label, "length", i))
        actual = f.data if isinstance(f, Form) else {():f}
        if clean(actual) != clean(expected):
            keys = sorted(k for k in actual.keys() | expected.keys()
                          if actual.get(k,0) != expected.get(k,0))
            raise ValueError((label, i, [(k, actual.get(k,0), expected.get(k,0))
                                         for k in keys[:4]]))
        total += 1
    if not total:
        raise ValueError((label, "empty"))
    return total


def subsets(s,k):
    return [frozenset(t) for t in sets(sorted(s),k)]


FIVE = frozenset(range(5))
TRIPLES = subsets(FIVE,3)


def canonical_fives():
    # Build the action on the ten triples, then map each mask to its minimum.
    index = {t: 1 << i for i,t in enumerate(TRIPLES)}
    actions = [tuple(index[frozenset(p[x] for x in t)] for t in TRIPLES)
               for p in permutations(range(5))]
    return {m:min(sum(v for i,v in enumerate(p) if m >> i & 1) for p in actions)
            for m in range(1024)}


def fives(n,a,j,canonical):
    marked = frozenset(range(j))
    for mask in range(1024):
        holes = [t for i,t in enumerate(TRIPLES) if mask >> i & 1]
        quads = [(q,sum(t <= q for t in holes)) for q in subsets(FIVE,4)]
        if any(not e and q & marked for q,e in quads):
            continue
        d = Counter()
        d[()] = 10**15 * len(holes)
        d["f5",canonical[mask]] -= n-5
        for q,e in quads:
            r = len(q & marked)
            d["F",] += int(e == 0)
            d["cons",r,e] += (n-a-r if r == j else -(a-len(q-marked)))
        for t in holes:
            for x in t:
                d["degree",int(x in marked),len((t-{x}) & marked)] += 1
        for t,u in sets(holes,2):
            for x in t & u:
                signature = sorted(len((f-{x}) & marked) for f in (t,u))
                d[("stars",int(x in marked),*signature)] += 1 if len(t|u)==4 else n-4
        for p in subsets(FIVE,2):
            tips = {x for x in FIVE-p if p | {x} in holes}
            d["pair",len(p & marked),len(marked-p),len(tips-marked),len(tips & marked)] += 1
        for t in TRIPLES:
            profile = sorted(sum(f <= t | {x} and f != t for f in holes) for x in FIVE-t)
            d[("extend",int(t in holes),*profile)] += 1
        yield d


def points(n,a,c,A):
    sizes = [a-1+c,n-a-c]
    limits = [C(sizes[0],2),prod(sizes),C(sizes[1],2)]
    cap = A + 22*c
    for totals in product(*(range(1+min(k,cap)) for k in limits)):
        if sum(totals)>cap:
            continue
        d = Counter()
        for i,k in enumerate(totals):
            d["degree",c,i] = -k*C(n-3,2)
            for j in range(i,3):
                d["stars",c,i,j] = -(n-4)*k*(totals[j]-int(i==j))//(1+int(i==j))
        yield d


def choices(mults,k):
    # Assign k unordered objects to bins, then choose the objects within bins.
    for seq in bags(range(len(mults)),k):
        count = [seq.count(i) for i in range(len(mults))]
        ways = prod(C(m,b) for m,b in zip(mults,count))
        if ways:
            yield seq,count,ways


def pairs(n,a,r,A):
    u,v = a-2+r,n-a-r
    for x,y in product(range(u+1),range(v+1)):
        bins = [u-x,x,v-y,y]
        t = x+y
        d = Counter()
        for i,m in enumerate(bins):
            d[("pairG" if i%2==0 else "pairX"),r,t,i//2] -= m
        d["bound",r,t] = -((n-2)*t + 2*(2*A+22*r)-2*t)
        for _,(g,i,h,j),w in choices(bins,3):
            d["pair",r,h+j,i,j] -= w
        for _,counts,w in choices([n-2-t,t],4):
            d["n4",counts[1]] -= w
        yield d


def triples(n,a):
    for j in range(min(3,n-a)+1):
        for hole in (0,1):
            # Each pair count equals the root bit plus blocked external tips.
            vals = range(hole,n-2+hole)
            for left,right in product(bags(vals,j),bags(vals,3-j)):
                d = Counter()
                t = left+right
                for i,x in enumerate(t):
                    c = int(i<j)
                    d[("pairX" if hole else "pairG"),j-c,x,c] += 1
                    d["bound",j-c,x] += sum(t)
                if hole:
                    d["star3",1,-1,sum(x-1 for x in t)] += 1
                    yield d
                    continue
                for degree in range(a-2):
                    if degree==1 or (j and degree):
                        continue
                    if not max(t) <= n-3-degree <= sum(t):
                        continue
                    face = d.copy()
                    face["star3",0,degree,sum(t)] += 1
                    if degree:
                        face["C",degree] -= degree
                        for x in t:
                            for threshold in range(x,n-3-degree):
                                face["spread",degree,threshold] -= degree
                    yield face


def outside(n,a):
    for j in (0,1):
        for x,y,z in product(range(n-2),repeat=3):
            if x+y+z>n-3 or (not j and (x==1 or x>a-3)):
                continue
            counts = (x,y,z,n-3-x-y-z)
            d = Counter()
            d["star3",j,-1 if j else x,y+2*z+3*counts[3]] -= 1
            for k in (2,3):
                for seq,_,w in choices(counts,k):
                    d[(("extend" if k==2 else "n3"),j,*seq)] -= w
            yield d


def payment(n,a,profile):
    def safe(m,faces):
        return prod(Fraction(max(0,m-3-c-i),m-4-i)
                    for i,c in enumerate(sorted(faces,reverse=True)))
    if a==18:
        miss = sum(Fraction(count,C(4,k))*sum(safe(18,f) for f in sets(profile,k))
                   for k,count in [(2,36),(3,288),(4,2538)])
        weight = 198/(3060-miss)
    else:
        q = 16 if a<18 else 20
        size = max(a,q)
        den = 1+(q-4)*(1-safe(size,profile))
        den += Fraction(size-q,size-4)*sum(c-1 for c in profile)
        weight = 1/den
    return int(3*10**15*C(n-3,2)*weight)


def blocks(n,a):
    for p in bags(range(2,a-2),4):
        d = Counter()
        index = sum(c-1 for c in p)
        d[()] = payment(n,a,p)
        d["F",] -= n-4
        d["rank",index] += 1
        for c in p:
            d["C",c] += 1
        for c,e in permutations(p,2):
            for j in range(n-3-e,n-3-c):
                d["spread",c,j] += 1
        for j in range(1,a-3):
            if all(c>j for c in p):
                d["mint",index,j] -= 1
            if any(c>j for c in p):
                d["maxt",index,j] += 1
        yield d


def volumes(n,a):
    for k,j,i in product(range(a-3),repeat=3):
        if i+j+k>a-4:
            continue
        outside = [0]*(n-4-i-j-k)+[1]*i+[2]*j+[4]*k
        index = sum(outside)
        if index < 4:
            continue
        d = Counter()
        d["rank",index] -= 1
        for x,y in sets(outside,2):
            d["sig",x,y] -= 1
        for t in range(1,n-3):
            if outside.count(4)>=t:
                d["mint",index,t] += 1
            if n-4-outside.count(0)>=t:
                d["maxt",index,t] -= 1
        yield d


def sixes(canonical):
    six = frozenset(range(6))
    triples = TRIPLES + [p|{5} for p in subsets(FIVE,2)]
    for mask in squares.orbits(triples):
        holes = {t for i,t in enumerate(triples) if mask >> i & 1}
        d = Counter()
        for t in triples:
            profile = sorted(sum(f <= t | {x} and f!=t for f in holes) for x in six-t)
            d[("n3",int(t in holes),*profile)] += 1
        for p in subsets(six,2):
            d["n4",sum(p<=h for h in holes)] += 1
        for v in six:
            bits = sum(1<<i for i,t in enumerate(subsets(six-{v},3)) if t in holes)
            d["f5",canonical[bits]] += 1
        quads = {q for q in subsets(six,4) if not any(t<=q for t in holes)}
        for q in quads:
            x,y = sorted(sum((q-{v})|{u} in quads for v in q) for u in six-q)
            d["sig",x,y] += 1
        yield d


def controls(canonical):
    """Change one price sign in each actual generator. Keep the model unchanged."""
    n,a = 20,16
    def flipped(name):
        def price(*key):
            return (-1 if key[0]==name else 1)*variable(*key)
        return price
    spread = [[] for _ in range(n-2)]
    for c in range(2,a-2):
        spread[c] = [(j,variable("spread",c,j)) for j in range(n-3-c)]
    probes = [
        ("G",check.masks(n,a,0,flipped("F")),fives(n,a,0,canonical)),
        ("V",check.vertices(n,a,0,flipped("degree")),points(n,a,0,53)),
        ("P",check.pairs(n,a,0,flipped("n4")),pairs(n,a,0,53)),
        ("T",check.triples(n,a,flipped("pairG"),spread),triples(n,a)),
        ("Y",check.profiles(n,a,flipped("star3")),outside(n,a)),
        ("B",check.blocks(n,a,flipped("C"),spread),blocks(n,a)),
        ("Z",check.volumes(n,a,flipped("rank")),volumes(n,a)),
        ("U",check.sixes(n,flipped("n3"),[]),sixes(canonical)),
    ]
    for label,actual,model in probes:
        try:
            compare(label,actual,model)
        except ValueError as err:
            info = err.args[0]
            if not (isinstance(info,tuple) and len(info)==3 and info[0]==label
                    and type(info[1]) is int and info[2]):
                raise
            continue
        raise ValueError(("missed sign",label))
    print("Rejected all eight generator sign changes.")


def run():
    canonical = canonical_fives()
    controls(canonical)
    for n,A in [(20,53),(21,62)]:
        counts = Counter()
        counts["U"] += compare("U",check.sixes(n,variable,[]),sixes(canonical))
        for a in range(13,n+1):
            spread = [[] for _ in range(n-2)]
            for c in range(2,a-2):
                spread[c] = [(j,variable("spread",c,j)) for j in range(n-3-c)]
            for j in range(min(5,n-a)+1):
                counts["G"] += compare("G",check.masks(n,a,j,variable),fives(n,a,j,canonical))
            for j in range(min(1,n-a)+1):
                counts["V"] += compare("V",check.vertices(n,a,j,variable),points(n,a,j,A))
            for j in range(min(2,n-a)+1):
                counts["P"] += compare("P",check.pairs(n,a,j,variable),pairs(n,a,j,A))
            counts["T"] += compare("T",check.triples(n,a,variable,spread),triples(n,a))
            counts["Y"] += compare("Y",check.profiles(n,a,variable),outside(n,a))
            counts["B"] += compare("B",check.blocks(n,a,variable,spread),blocks(n,a))
            counts["Z"] += compare("Z",check.volumes(n,a,variable),volumes(n,a))
        print(n,sorted(counts.items()),flush=True)


if __name__=="__main__":
    run()
