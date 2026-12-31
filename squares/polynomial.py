"""Independent expansion of the section 5 polynomials for every six-point type.

Run with python3 -IBS squares/polynomial.py. Python 3.11+, standard library.
The formula side uses sets of points, never evaluator bit probes.
"""
from collections import Counter
from itertools import combinations, combinations_with_replacement, permutations
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "ci"))
import check
import coefficients
import squares

S = frozenset(range(6))
TRIPLES = [frozenset(t) for t in combinations(range(5), 3)]
TRIPLES += [frozenset((i, j, 5)) for i, j in combinations(range(5), 2)]
P = [frozenset(p) for p in combinations(range(6), 2)]


def require(cond, detail):
    if not cond:
        raise ValueError(detail)


def key(tag, x, y, coefficient):
    # Monomial in symmetric polynomial coordinates, grouped by geometric factor.
    return tag, min(x, y), max(x, y), coefficient


def literal(holes):
    poly = Counter()
    for p in P:
        # Use the reverse orientation and unordered extension pairs. Only
        # off-diagonal terms have to be doubled. See SixFlags.flip.
        v, u = sorted(p)
        flags = {}
        for q in P:
            if p.isdisjoint(q):
                i = sum(p | {x} in holes for x in q)
                x = int(q | {u} in holes)
                y = int(q | {v} in holes)
                flags[q] = 3*i+x+y, i, x-y
        for q, r in combinations_with_replacement(flags, 2):
            a, b, d = flags[q]
            e, f, g = flags[r]
            span = len(p | q | r)
            mult = 1 if q == r else 2
            poly[key(9, a, e, span)] += mult
            poly[key(3, b, f, span)] += mult*d*g

    # An eligible order first lists the complements of missing internal
    # triples, then the remaining points. This enumerates both groups freely.
    for out in P:
        b = S - out
        first = {v for v in b if b - {v} in holes}
        tag = 10 + len(first)
        for left in permutations(first):
            for right in permutations(b-first):
                order = left + right
                def index(z):
                    digits = [int({i, j, z} in holes) for i, j in combinations(order, 2)]
                    return int("".join(map(str, reversed(digits))), 2)
                x, y = map(index, out)
                poly[key(tag, x, x, 5)] += 1
                poly[key(tag, y, y, 5)] += 1
                poly[key(tag, x, y, 6)] += 2
    return {k: v for k, v in poly.items() if v}


def from_program(parts):
    result = Counter()
    two, four = parts
    for (tag, i, j, overlap), m in two:
        require(tag in (3, 9) and overlap in range(3), "pair channel")
        result[key(tag, i, j, 6-overlap)] += m
    for (t, i, j), m in four:
        require(t in range(5), "quad channel")
        result[key(t+10, i, i, 5)] += m
        result[key(t+10, j, j, 5)] += m
        result[key(t+10, i, j, 6)] += 2*m
    return {k: v for k, v in result.items() if v}


def by_vector(n, forms):
    values = {}
    factors = {4: 2, 5: n-4, 6: (n-4)*(n-5)}
    for row in forms:
        require(all(type(x) is int for x in row) and row[0] > 0, "integer prices")
        if len(row) == 66:
            tag, vec, scale = 10+row[1], row[2:], {5: 1, 6: n-5}
            require(tag in range(10, 15), "root type")
        else:
            tag, vec, scale = len(row)-1, row[1:], factors
            require(tag in (3, 9), "pair dimension")
        values.setdefault(tag, []).append((row[0], vec, scale))

    def evaluate(channels):
        total = 0
        for tag, terms in channels.items():
            for price, vec, scale in values.get(tag, ()):
                total += price * sum(mult * vec[x] * vec[y] * scale[size]
                                     for x, y, size, mult in terms)
        return total
    return evaluate


def main():
    require(TRIPLES == list(check.TRIPLES) + [pair | {5} for pair in check.PAIRS],
            "label convention")
    reps = coefficients.independent_reps()
    require(len(reps) == 2136 and reps == tuple(squares.orbits(TRIPLES)), "representatives")
    tests = squares.products(TRIPLES)
    cases = []
    count = 0
    for n in (20, 21):
        for a in range(13, n+1):
            data = check.load(n, a)
            require((data["order"], data["active"]) == (n, a), "parameters")
            forms = data["forms"]
            count += len(forms)
            cases.append((n, a, by_vector(n, forms), squares.evaluator(n, forms)))
    require((len(cases), count) == (17, 164), "inventory")
    rows = checks = 0
    classes = set()
    for mask in reps:
        h = {t for i, t in enumerate(TRIPLES) if mask & (1 << i)}
        poly = literal(h)
        parts = squares.local(mask, tests)
        require(poly == from_program(parts), ("square polynomial", mask))
        rows += len(poly)
        channels = {}
        for (tag, x, y, span), mult in poly.items():
            channels.setdefault(tag, []).append((x, y, span, mult))
            classes.add((tag, span))
        for n, a, ref, actual in cases:
            require(ref(channels) == actual(*parts), ("price", n, a, mask))
            checks += 1
    require(classes == {(t, k) for t in (3, 9) for k in (4, 5, 6)}
            | {(t, k) for t in range(10, 15) for k in (5, 6)}, "channels")
    print("PASS 1,048,576 labelled masks in 2,136 orbits. All 16 channel/span classes.")
    print(f"PASS {rows:,} nonzero monomials grouped by span. All coefficients agree.")
    print(f"PASS {checks:,} exact prices for 17 certificates using {count} vectors.")


if __name__ == "__main__":
    main()
