"""Independent test inputs for the local scoring rules at orders 20 and 21."""
from itertools import combinations as choose
from collections import Counter
import argparse

# n, b -> number of present triples, tetrahedra, maximum incident holes
# on the active set and on its complement.
EXPECTED = {
    (20, 4): (828, 1280, 46, 74),
    (20, 5): (788, 897, 49, 74),
    (20, 6): (754, 605, 51, 74),
    (20, 7): (736, 567, 53, 75),
    (21, 4): (968, 1612, 54, 82),
    (21, 5): (924, 1148, 57, 82),
    (21, 6): (887, 789, 59, 82),
    (21, 7): (866, 821, 60, 84),
    (21, 8): (841, 495, 62, 84),
}


def example(n, b):
    """Return all present triples, as sorted tuples, on vertices 0 through n-1."""
    if (n, b) not in EXPECTED:
        raise ValueError("use a pair listed in EXPECTED")
    a = n - b
    u = a - 8 if b <= 6 else 5
    R, Y = range(u), range(u, a)
    if b <= 6:
        F = {(i, j) for i in range(3) for j in range(3, n - 14)}
    elif b == 7:
        F = {(0, 1), (0, 2), (3, 4)}
    else:
        F = {p for p in choose(R, 2) if p[1] - p[0] in (1, 4)}
    G = F | {(i, j) for i in R for j in Y}
    D = set()
    if b >= 7:
        D = {(i, j) for i in range(5, 9) for j in range(9, a)}
        D.update({(0, 3), (0, 4)} if b == 7 else set(choose(R, 2)) - F)
    out = set()
    for i, j, k in choose(range(n), 3):
        if k < a:
            if not (i < j < u <= k and (i, j) in F):
                out.add((i, j, k))
        elif i < a:
            special = b >= 7 and k == n - 1
            if j < a:
                keep = (i, j) in (D if special else G)
            else:
                keep = special or i in Y
            if keep:
                out.add((i, j, k))
    return out


def inspect(n, b, H):
    # Reconstruct the active set and all degrees from the triples alone.
    points = range(n)
    triples = set(choose(points, 3))
    if not H <= triples:
        raise ValueError("unknown triple")
    blocks = [t for t in choose(points, 4) if set(choose(t, 3)) <= H]
    active = {v for t in blocks for v in t}
    if active != set(range(n - b)):
        raise ValueError("marks")
    face_degrees = Counter(t for B in blocks for t in choose(B, 3))
    if 1 in face_degrees.values():
        raise ValueError("face of degree one")
    holes = Counter(i for t in triples - H for i in t)
    A = {20: 53, 21: 62}[n]
    if any(holes[v] > A + 22 * (v not in active) for v in points):
        raise ValueError("hole cap")
    # For each active point, exhibit 11 tetrahedra through it, pairwise
    # sharing no face. Every common face would contain the chosen point.
    for v in sorted(active):
        used = set()
        for block in blocks:
            if v in block:
                pairs = set(choose([w for w in block if w != v], 2))
                if used.isdisjoint(pairs):
                    used.update(pairs)
        if len(used) < 33:
            raise ValueError("insufficient packing")
    return (len(H), len(blocks), max(holes[i] for i in active),
            max(holes[i] for i in set(points) - active))


def control(n, b, H, why):
    try:
        inspect(n, b, H)
    except ValueError as err:
        if str(err) == why:
            return
        raise
    raise RuntimeError("control accepted: " + why)


def run():
    opt = argparse.ArgumentParser(description=__doc__)
    opt.add_argument('--emit', type=int, nargs=2, metavar=('N', 'B'),
                     help='print just one system, one present triple per line')
    cli = opt.parse_args()
    if cli.emit:
        n, b = cli.emit
        H = example(n, b)
        if inspect(n, b, H) != EXPECTED[n, b]:
            raise RuntimeError("unexpected totals")
        for t in sorted(H):
            print(*t)
        return
    print('n a b triples tetrahedra max_active_holes max_inactive_holes')
    for n, b in EXPECTED:
        H = example(n, b)
        counts = inspect(n, b, H)
        if counts != EXPECTED[n, b]:
            raise RuntimeError((n, b, counts))
        print(n, n - b, b, *counts)
    H = example(20, 7)
    control(20, 6, H, "marks")
    control(20, 7, H - {(0, 5, 13)}, "hole cap")
    # Leave only one tetrahedron through the all-Y face 5,6,7.
    cut = {(5, 6, v) if v > 6 else (v, 5, 6)
           for v in range(13) if v not in (5, 6, 7, 8)}
    control(20, 7, H - cut, "face of degree one")
    print("Nine systems checked. Rejected all three negative controls.")


if __name__ == '__main__':
    run()
