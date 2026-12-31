# Test families with four to eight inactive points

Javi Lopez · 31 December 2026 · [EPAD vghzyx](https://erdosproblemaday.com/submission/vghzyx)

These are inputs for an independent test of the [local scoring rules](SCORE-MAP.md). They cover every pair of parameters with $n=20,21$ and $13\le a\le n-4$. In each system the points marked inactive are **exactly** the points in no tetrahedron. No present triple lies in exactly one tetrahedron. The hole caps are those of [(2)](paper.tex#L207-L212). These examples do not impose (1), the packing inequality that a counterexample would require. The construction tests the generators. It does not assert the existence of a counterexample.

## Construction

Use points $0,\ldots,n-1$. Put $a=n-b$ and let $I$ be the last $b$ points. Split the first $a$ points into $R=\{0,\ldots,u-1\}$ and its complement $Y$ among the first $a$. If $b\le6$, set $u=a-8$. Otherwise set $u=5$ and call the last point of $I$ special. There is no special point when $b\le6$.

Choose a triangle-free graph $F$ on $R$ as follows.

| Case | Edges of $F$ |
|---|---|
| $b\le6$ | All pairs from $\{0,1,2\}$ to $\{3,\ldots,n-15\}$ |
| $b=7$ | $01,02,34$ |
| $b=8$ | The cycle $0,1,2,3,4,0$ |

Write $G$ for $F$ together with all pairs from $R$ to $Y$. If there is a special point, define $D$ to consist of the complete bipartite graph between $\{5,6,7,8\}$ and the rest of $Y$, and a second graph on $R$. For $b=7$ the latter has edges $03,04$. For $b=8$ it is the complement of the five-cycle on $R$. In both cases $D$ is triangle-free and disjoint from $G$.

The following rules specify all **present** triples.

1. With no point in $I$, take all triples except a pair of $F$ together with one point of $Y$.
2. With one point in $I$, take its link on the active set to be $G$, or $D$ for the special point.
3. With two points in $I$, allow every third point in $Y$. If one of the two is special, allow every active third point.
4. With three points in $I$, take nothing.

## Why these marks work

A tetrahedron with three or four marked points would contain an absent all-marked triple. With two ordinary marked points, both other points would be in $Y$, which has no internal edge in $G$. With an ordinary and a special marked point their common pair would have to belong to both $D$ and $G$. With just one marked point the other three points must span a triangle in its link. There is no such triangle in $D$. Every triangle of $G$ has a pair of $F$ and one point in $Y$, precisely the missing triples in rule 1.

Conversely, all four-subsets of $R$ and of $Y$ are tetrahedra, and both parts have at least five points. A triple in $R$ therefore has at least $u-3\ge2$ extensions. Every other present triple on the active set extends by each unused point of $Y$, giving at least five extensions. This proves the claimed activity and rules out tetrahedron degree one.

## Checks from the triples

The table gives the largest numbers of incident holes over each colour. The limits are $(53,75)$ at order 20 and $(62,84)$ at order 21. For example, with $n=21,b=8$, an ordinary marked point has $8\cdot5+5+6\cdot8+13=106$ incident triples, leaving $190-106=84$ holes. A point of $Y$ misses five triples from $F$, seven other points of $Y$ times seven ordinary marks, and eight missing neighbours in $D$. This gives $5+49+8=62$.

| $n$ | $a$ | $b$ | Present triples | Tetrahedra | Active max | Inactive max |
|---:|---:|---:|---:|---:|---:|---:|
|20|16|4|828|1280|46|74|
|20|15|5|788|897|49|74|
|20|14|6|754|605|51|74|
|20|13|7|736|567|53|75|
|21|17|4|968|1612|54|82|
|21|16|5|924|1148|57|82|
|21|15|6|887|789|59|82|
|21|14|7|866|821|60|84|
|21|13|8|841|495|62|84|

[The checker](ci/inactive.py) uses the standard library only. It rebuilds all tetrahedra and incident hole counts directly from the triples. At each active point it also constructs at least eleven tetrahedra through that point with no shared triple, by taking compatible tetrahedra in lexicographic order. It checks that changing the marks, exceeding a cap or creating a degree-one triple is caught. The second command prints one example, one present triple per line, with no header.

```sh
python3 -IBS ci/inactive.py
python3 -IBS ci/inactive.py --emit 21 8
```

The 31 December question from the EPAD reviewer prompted these examples. OpenAI Codex (Astra) constructed and checked them under Javi Lopez's direction.
