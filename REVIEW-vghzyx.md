# A single incidence check for orders 18 through 21

[Orders 20 and 21. Check each local scoring rule coefficient by coefficient against the incidence counts](SCORE-MAP.md)

This guide follows the counting argument in [§§5–8](paper.tex#L265-L610) and gives the specialisations for [order 18](https://github.com/Javilop/erdos-719-eighteen-vertices/blob/46fff23656a2c482f2744aa02895f6ebc2172127/paper.tex#L163-L432) and [order 19](https://github.com/Javilop/erdos-719-nineteen-vertices/blob/9c4a8d0f310d3dedb30f5b7d1ee393525d0ee2f4/paper.tex#L163-L538). All counts below use the original $n$ points, even when the sampling argument pads or discards inactive points.

## Inputs to the comparison

Write $d$ for the number of missing triples (holes), $m$ for the largest packing of tetrahedra without a repeated triple, $a$ for the number of points occurring in tetrahedra, and $b=n-a$. Mark the $b$ inactive points. A counterexample at the current order with the fewest triples would have the following parameters.

| $n$ | $a$ | $d+3m\le R_n$ | hole cap $A$ at an active point | scale $L/\binom{n-3}2$ |
|---|---|---:|---:|---:|
|18|12–18|329|38|$10^7$|
|19|12–19|395|46|$10^7$|
|20|13–20|467|53|$10^{15}$|
|21|13–21|545|62|$10^{15}$|

The cap at a marked point is $A+22$. No present triple has tetrahedron degree one. These are inputs from minimality, the preceding order, the increment bound and the deletion theorem through ten. For the extra exclusion $a=12$ at orders 20 and 21, [the short split argument](paper.tex#L214-L236) uses $p_v\ge11$ at active points. Here $p_v$ counts a largest pair-disjoint packing in the link of tetrahedra through $v$. Covering that link by at most $2p_v$ pairs would allow deletion of those pairs coned with $v$ and the packed triples themselves. This costs at most $3p_v$ triples and leaves a family whose packings extend by the $p_v$ removed rows, contradicting minimality. Three missing pairs at $v$ would fit in one part of a $6+5$ split, leaving at most 22 useful internal pairs. Summing over the twelve active points and dividing by three leaves at most eight holes on that set. At least $165-8-18=139$ triples remain in the link, and summing labels mod 11 partitions them into eleven packings. Thus $p_v\ge13$, when even all 25 internal pairs would suffice.

The other input is a bound $m\ge\sum_B w(B)$ for the tetrahedra $B$. For order 18 use the [complete design on 16 slots](https://github.com/Javilop/erdos-719-eighteen-vertices/blob/46fff23656a2c482f2744aa02895f6ebc2172127/paper.tex#L163-L182) with ambient size $\max(a,16)$. At higher orders take the complete system on 16 for $a\le17$ and on 20 for $a\ge19$, with ambient size at least $a$ as in [§4](paper.tex#L238-L262).

The remaining case $a=18$ at orders 19–21 uses [eleven starters modulo 18](https://github.com/Javilop/erdos-719-nineteen-vertices/blob/9c4a8d0f310d3dedb30f5b7d1ee393525d0ee2f4/paper.tex#L213-L263). Record the fourth point against each triple in their translates. There are 792 distinct keys from 198 blocks. Of the 2862 nonblocks, 2538, 288 and 36 have respectively four, three and two such keys. Conditioned on a nonblock with a given number of covered faces, uniform labelling makes those faces a uniform subset of that size. Their completion slots are outside the four-set and distinct, since a shared completion would make two blocks share a triple. Reveal their labels in decreasing order of face degrees $x_i$, starting at $i=0$. Given any preceding successful exposures, at most $x_i-1$ of $14-i$ labels are forbidden. Let $Q_j$ average $\prod_i\frac{(15-i-x_i)_+}{14-i}$ over the $j$-subsets, with one factor per face.

In independent rounds of this labelling let a row win when it is sampled in the first round that samples it or a neighbour sharing a face. Two neighbours cannot win in the same round or in different rounds. Each row wins with probability at least $198/(3060-2538Q_4-288Q_3-36Q_2)$, by dividing its selection probability by the upper bound on the chance of any hit in one round. This gives the [partial-design weight](ci/check.py#L175-L197).

## The records and the signs

Give each five-set $L/\binom{n-3}2$ per hole and give each tetrahedron $\lfloor3Lw(B)\rfloor$ in its first record. The sum is at most $L(d+3m)$. Here is how to check the adjustments.

**Two records for one tetrahedron.** Its four faces have degrees $c_i$. Each extends to $c_i-1$ outside points. A point extending three faces extends all four, since the three already test every pair of $B$. Let $z_j$ count outside points extending $j=0,1,2,4$ faces. Then
$$
\sum_j z_j=n-4,\quad z_0\ge b,\quad
\sum_j jz_j=\sum_i(c_i-1),\quad z_4\le\min_i(c_i-1)\le\max_i(c_i-1)\le n-4-z_0 .
$$
Thus **rank** cancels. At a fixed total, **mint** adds the threshold indicator for $z_4$ and subtracts that for the minimum. **maxt** adds that for the maximum and subtracts that for $n-4-z_0$. Both differences are nonpositive.

For **sig**, choose the tetrahedron and an unordered pair of outside points $u,v$. Equivalently, choose a six-set and an edge $uv$ in the graph where an edge leaves a tetrahedron upon deletion. Neighbours of $v$ other than $u$ indicate precisely the vertices that can be replaced by $u$. Thus the two types are the two endpoint degrees minus one in reverse order. Each unordered class has count $z_i z_j$ for $i<j$ or $\binom{z_i}2$ for a tie, cancelling [the second record](ci/check.py#L216-L235).

**Two records for one triple.** Let $t_p$ count the holes on a pair, $s_f=\sum_{p\subset f,\ |p|=2}t_p$ and $J$ indicate a hole $f$. An outside point $u$ blocks exactly the number of holes in $f\cup\{u\}$ minus $J$. Let $m_i$ count points blocking $i$ pairs. Then $\sum_i i m_i=s_f-3J$ because $f$ itself is counted three times when missing. A present $f$ has degree $m_0$, while a hole uses the convention $c_f=-1$. This cancels **star3**. For **extend** and **n3**, choosing two or three distinct outside points with sorted counts of multiplicities $r_i$ gives $\prod_i\binom{m_i}{r_i}$ choices, exactly the debit [on the triple profile](ci/check.py#L157-L172). There is no ordering factor. A present triple's blocked set is the union of three sets of sizes $t_p$, giving the upper and lower bounds on $c_f$ in [the finite ranges](paper.tex#L544-L565).

**Other incidences.** The following counts are per fixed object. They give the negative entries that balance the additions in [the five-set scores](ci/check.py#L62-L93) and [six-set scores](ci/check.py#L254-L298).

| Rule | Count or cancellation |
|---|---|
| cons | A four-set with $r$ marks has $a-4+r$ unmarked and $b-r$ marked extensions. The two charges are the opposite counts with opposite signs. |
| degree, stars | A hole at a point has $\binom{n-3}2$ extensions. Two holes at the point span four or five vertices, giving $n-4$ copies of weight one or one of weight $n-4$. Count unordered pairs once at each common centre. |
| pair | With $r$ marks on the pair, split the outsiders by mark and by hole status. For three extensions take the product of the four binomial choices from these four bins. |
| pairG, pairX | At a pair, by opposite colour, use the number of present and missing completions respectively. At order 18 pool the colours. |
| C, F, f5 | A face of degree $c$ is used $c$ times. A tetrahedron occurs in $n-4$ five-sets. A five-set of any given uncoloured type occurs in $n-5$ six-sets. |
| n4 | For $i$ hole completions at $p$ in a six-set use $\binom{t_p}i\binom{n-2-t_p}{4-i}$. |

**Two further nonpositive changes.** For $p=uv$ with $r$ marks, sum $s_f$ over *all* triples containing $p$. There are $n-2$ contributions of $t_p$ and the others give $2d_u-t_p+2d_v-t_p$, where $d_x$ counts incident holes. Hence **bound** charges at most $(n-4)t_p+4A+44r$. At order 18 **cap** pools the rule by $t_p$ while retaining the actual cap on each pair. For **spread**, if two faces $f,g$ have $c_f=c<n-3-j\le c_g$, their shared pair has at least $1+c_g$ present triples, so at most $j$ holes. For fixed $f$ on one block, its other faces yield distinct shared pairs. Each eligible pair of $f$ is therefore charged at most $c$ times. This explains the [triple debit](ci/check.py#L133-L154). The multipliers for these two rules and the two threshold rules must be nonnegative.

**Squares.** For orders 20 and 21 subtract positive multiples of [the square scores](paper.tex#L265-L328). For ordered extensions of a pair, the equal, overlapping and disjoint cases have multiplicities $\binom{n-4}2,n-5,1$. Multiplication by $2,n-4,(n-4)(n-5)$ respectively makes all three equal. Reversing the root changes either neither sign or both. For an ordered four-point root the diagonal terms occur $n-5$ times apiece and each unordered cross product gets $2(n-5)$ once. Each total before subtraction is therefore a positive factor times a sum of squares. A local score may have either sign.

**Scope changes.** At order 18 omit F, f5 and n4 throughout. For $n=18$ with $a<16$ also omit the six-set and second block scores with their associated rules. At order 18 the second block range may drop $z_0\ge b$, a safe enlargement. At orders 20 and 21 the uncoloured six-set minimum uses all 2,136 classes of labelled masks up to permutation, including those with tetrahedra. The earlier orders also have direct checks over all $2^{20}$ masks for [18](https://github.com/Javilop/erdos-719-eighteen-vertices/blob/46fff23656a2c482f2744aa02895f6ebc2172127/ci/full.py) and [19](https://github.com/Javilop/erdos-719-nineteen-vertices/blob/9c4a8d0f310d3dedb30f5b7d1ee393525d0ee2f4/ci/full.py).

## Combining the minima

For records on $r=1,2,5$ points multiply each minimum with $i$ marks by $\binom a{r-i}\binom bi$. Add $\binom n3(T+Y)$ for the two triple records and $\binom n6 U$ for six-sets. The tetrahedron contribution is bounded below by $\binom n4\min(0,B_*+Z)$. Both records occur once per tetrahedron, even if their minima occur on incompatible data. Use zero for omitted records. The resulting sum $M$ must satisfy $M\le L(d+3m)\le LR_n$.

Two arithmetic checks illustrate the cancellations.

* At [order 19 with $a=18$](https://github.com/Javilop/erdos-719-nineteen-vertices/blob/9c4a8d0f310d3dedb30f5b7d1ee393525d0ee2f4/data/a18.json), degrees $(3,3,3,12)$ give $w=4004/53665$ and initial charge $268599645$. Adding F, C, spread, rank, mint and maxt gives $268599645-476039895+35526245+306861+0-248565+171855708=-1$. The second minimum is $-31$ at $(z_0,z_1,z_2,z_4)=(3,0,12,0)$. Thus the block term is $-124032$.
* In [the closest comparison at order 21](data/n21-a13.json), take the six-point holes $012,035,045,125,134,234$ on points 0 through 5. The terms n3, n4, f5 and sig give $31267208365792+91184422909950-696378050101062+0$. Subtract the local pair and quadruple scores $-523095320852376$ and $-50831097474312$. This yields $U=-498632$. The totals in order five-sets, points, pairs, triples, tetrahedra, six-sets are $129208729725642726144$, $-45800167650031511918$, $-2469918$, $-369740$, $-347130$, $-27057766848$. Their sum is $83408562048550260590$, exceeding $545L$ by $23562048550260590$.

The [comparisons here](counts.txt) use [independent minima for each type](ci/check.py#L301-L346). The least surpluses at orders 18, 19, 20 and 21 are respectively $435051321,75660617,177678871722018749,23562048550260590$, at $a=15,17,17,13$. These contradictions depend on the input bounds stated at the start.
