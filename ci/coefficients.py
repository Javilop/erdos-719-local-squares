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

from functools import lru_cache
from pathlib import Path
import sys

# -I omits the script directory. Only add the siblings of this checked-in file.
if __name__ in ("__main__", "__mp_main__") and sys.flags.isolated:
    sys.path.insert(0, str(Path(__file__).resolve().parent))

import check
import squares


class Form:
    """A sparse affine form. No evaluation at a chosen vector of prices."""
    __slots__ = ("data",)

    def __init__(self, data):
        self.data = data

    def add(self, other, sign):
        if type(other) is int and other == 0:
            return self
        if type(other) is Form and not other.data:
            return self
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
        if factor == 1:
            return self
        if not factor:
            return ZERO
        if len(self.data) == 1:
            (k,v), = self.data.items()
            return Form({k: factor*v})
        return Form({k: factor*v for k,v in self.data.items()})

    __rmul__ = __mul__


ZERO = Form({})


@lru_cache(maxsize=8192)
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


@lru_cache(maxsize=1)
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


@lru_cache(maxsize=1)
def independent_reps():
    """Partition all labelled six-sets by two generators of S6.

    A six-cycle and (0 1) generate all adjacent transpositions by conjugation.
    Positive powers suffice for inverse edges. The outer loop visits masks in
    increasing order, so its first unvisited mask is the orbit minimum.
    """
    triples = list(sets(range(5), 3)) + [(i,j,5) for i,j in sets(range(5),2)]
    def maps(perm):
        action = [1 << triples.index(tuple(sorted(perm[v] for v in t))) for t in triples]
        # Split each image into lookups on disjoint halves of the input.
        def half(bits):
            out = [0]
            for bit in bits:
                out.extend([x | bit for x in out])
            return out
        return half(action[:10]), half(action[10:])
    lo, hi = maps((1,2,3,4,5,0))
    left, right = maps((1,0,2,3,4,5))
    seen = bytearray(1<<20)
    reps = []
    for mask in range(1<<20):
        if seen[mask]:
            continue
        reps.append(mask)
        seen[mask] = 1
        pending = [mask]
        while pending:
            x = pending.pop()
            i,j = x & 1023, x >> 10
            for y in (lo[i] | hi[j], left[i] | right[j]):
                if not seen[y]:
                    seen[y] = 1
                    pending.append(y)
    if len(reps) != 2136 or not all(seen):
        raise ValueError("incomplete independent partition")
    return tuple(reps)


def sixes(canonical):
    six = frozenset(range(6))
    triples = TRIPLES + [p|{5} for p in subsets(FIVE,2)]
    for mask in independent_reps():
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


def orbit_check():
    reps = independent_reps()
    triples = TRIPLES + [p|{5} for p in subsets(FIVE,2)]
    actual = tuple(squares.orbits(triples))
    if actual != reps:
        raise ValueError("different six-point catalogue")
    print("All 1,048,576 six-point masks. Both methods give the same 2,136 minima.", flush=True)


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
    print("Rejected all eight generator sign changes.", flush=True)


# The fingerprints are row counts only. No submitted prices are loaded.
RULES = "BGPTUVYZ"
TOTALS = {
    20: (14712,27679,1265,125140,2136,171547,16806,4302),
    21: (19557,32584,1660,170423,2136,324708,22071,5436),
}
PARTS = ["U"] + [str(n)+r for r in "GVTYBZP" for n in (21,20)]


def part(name):
    if name not in PARTS:
        raise ValueError(name)
    if name == "U":
        orbit_check()
        canonical = canonical_fives()
        controls(canonical)
        return {(n,"U"):compare("U",check.sixes(n,variable,[]),sixes(canonical))
                for n in (20,21)}
    n,r = int(name[:2]),name[2]
    A = {20:53, 21:62}[n]
    total = 0
    for a in range(13,n+1):
        if r in ("B","T"):
            spread = [[] for _ in range(n-2)]
            for c in range(2,a-2):
                spread[c] = [(j,variable("spread",c,j)) for j in range(n-3-c)]
        if r == "G":
            for j in range(min(5,n-a)+1):
                total += compare(r,check.masks(n,a,j,variable),fives(n,a,j,canonical_fives()))
        elif r == "V":
            for j in range(min(1,n-a)+1):
                total += compare(r,check.vertices(n,a,j,variable),points(n,a,j,A))
        elif r == "P":
            for j in range(min(2,n-a)+1):
                total += compare(r,check.pairs(n,a,j,variable),pairs(n,a,j,A))
        elif r == "T":
            total += compare(r,check.triples(n,a,variable,spread),triples(n,a))
        elif r == "Y":
            total += compare(r,check.profiles(n,a,variable),outside(n,a))
        elif r == "B":
            total += compare(r,check.blocks(n,a,variable,spread),blocks(n,a))
        elif r == "Z":
            total += compare(r,check.volumes(n,a,variable),volumes(n,a))
    return {(n,r):total}


def run(parts=None, jobs=1):
    names = PARTS if parts is None else parts
    if not names or len(set(names)) != len(names):
        raise ValueError("empty or duplicated parts")
    def collect(results):
        counts = {}
        for name, result in zip(names,results):
            for (n,r),k in result.items():
                if (n,r) in counts or k != TOTALS[n][RULES.index(r)]:
                    raise ValueError(("row count",n,r,k))
                counts[n,r] = k
            print(name, sum(result.values()), "rows passed", flush=True)
        return counts
    if jobs == 1:
        counts = collect(map(part,names))
    else:
        from concurrent.futures import ProcessPoolExecutor
        with ProcessPoolExecutor(max_workers=jobs) as pool:
            counts = collect(pool.map(part,names))
    if set(names) != set(PARTS):
        print("Selected parts only. A complete run needs all 15 parts.")
        return
    if set(counts) != set(product(TOTALS,RULES)) or sum(counts.values()) != 942162:
        raise ValueError("incomplete replay")
    for n in (20,21):
        print(n,[(r,counts[n,r]) for r in RULES],flush=True)
    print("Complete replay of 942,162 rows.")


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--jobs", type=int, choices=range(1,5), default=1)
    parser.add_argument("--part", nargs="+", choices=PARTS)
    args = parser.parse_args()
    run(args.part, args.jobs)
