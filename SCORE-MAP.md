# Orders 20 and 21, from the counts to the actual scoring code

For [vghzyx](https://erdosproblemaday.com/submission/vghzyx), the issue here is whether the generators implement the incidence argument. This is a separate question from whether the final minima agree at the submitted prices.

[coefficients.py](ci/coefficients.py) passes a different formal variable for **each complete price key** to the actual generators in [check.py](ci/check.py). It compares their affine forms, row by row, to a direct construction from the counts below. The constant has its own coordinate. Missing terms have coefficient zero. Both the keys and their integer coefficients must agree and both streams must end together. For example, two distinct charges of opposite sign cannot hide a transposed key even if both submitted prices are zero.

For a quick run, see [Replaying the comparison](#replaying-the-comparison). The comparison uses no certificate prices. It tests all 17 choices $n=20,21$ and $13\le a\le n$, taking the uncoloured six-set list once per order. For the six-set list the square forms are set aside. The [square expansion](ci/identities.py#L233-L278) has its own checks and [argument](paper.tex#L265-L328).

| Record | Order 20 | Order 21 | Generator |
|---|---:|---:|---|
| Five-set G | 27,679 | 32,584 | [masks](ci/check.py#L62-L93) |
| Point V | 171,547 | 324,708 | [vertices](ci/check.py#L95-L110) |
| Pair P | 1,265 | 1,660 | [pairs](ci/check.py#L112-L131) |
| Triple T | 125,140 | 170,423 | [triples](ci/check.py#L133-L155) |
| Triple Y | 16,806 | 22,071 | [profiles](ci/check.py#L157-L173) |
| Block B | 14,712 | 19,557 | [blocks](ci/check.py#L198-L214) |
| Block Z | 4,302 | 5,436 | [volumes](ci/check.py#L216-L235) |
| Six-set U | 2,136 | 2,136 | [sixes](ci/check.py#L254-L299) |
| **Total** | **363,587** | **578,575** | |

## Reading the coefficient check

Let $a$ be the number of active vertices, $b=n-a$ the number of marked (inactive) vertices. Write $d$ for the number of missing triples, called holes, and $m$ for the maximum tetrahedron packing. Set $L=10^{15}\binom{n-3}2$. We start with $10^{15}$ per hole in each five-set and $\lfloor3Lw\rfloor$ per tetrahedron in B. The total is at most $L(d+3m)$ by the packing inequality. The new checker obtains the latter constant by exact rational arithmetic directly from the sampling probabilities, including the average over face subsets at $a=18$.

Here are the signed incidences. In each line the indices retained on the two sides are part of the key.

1. **G and V.** Delete one point from a five-set. If the remaining four have $r$ marks and $e$ holes, the key cons$(r,e)$ gets $b-r$ for an unmarked deletion and $-(a-4+r)$ for a marked one. Summing over the $a-4+r$ and $b-r$ extensions gives zero. At a fixed point split incident holes by the number of marks away from it. Each contributes degree in $\binom{n-3}2$ five-sets. An unordered pair of such holes contributes stars once per common centre. If the union has four vertices the contribution occurs $n-4$ times with weight one, otherwise once with weight $n-4$. V subtracts these totals, using a binomial for equal classes and a product for distinct classes.
2. **G and P.** With $r$ marks on a pair, there are $u=a-2+r$ unmarked and $v=b-r$ marked outsiders. Suppose $x,y$ of them complete a hole in their respective colours. Take three outsiders. If $l$ are marked and the missing completions number $i,j$ by colour, the multiplicity of pair$(r,l,i,j)$ is
$$
 \binom{x}{i}\binom{u-x}{3-l-i}\binom{y}{j}\binom{v-y}{l-j}.
$$
G adds one for the actual three. P subtracts this count. The check constructs the four bins and chooses an unordered multiset of three bin indices.
3. **P and T.** At a pair $p$ let $t_p=x+y$. Completing to a present or missing triple adds pairG or pairX in T, indexed by $r,t_p$ and the opposite colour. P subtracts the corresponding bin size. For the bound key, T adds $s_f=\sum_{p\subset f}t_p$ for each of the three pairs in $f$. At $p=uv$ its total across triples is
$$
 (n-2)t_p+(2d_u-t_p)+(2d_v-t_p)\le(n-4)t_p+4A+44r.
$$
Here $d_u$ counts incident holes, the active cap $A$ is 53 or 62, and each mark permits 22 more. P subtracts the upper bound. The multiplier is nonnegative.
4. **T, Y, G and U.** Put $J=1$ for a missing triple $f$ and zero otherwise. For each outside vertex count the holes on the three pairs of $f$ completed by that vertex. With $m_i$ vertices giving $i$, we have $\sum i m_i=s_f-3J$. A present triple has degree $c=m_0$, while a hole uses the sentinel $-1$. Thus star3 cancels between T and Y. A sorted sequence of two or three of these outside counts with multiplicities $b_i$ has $\prod_i\binom{m_i}{b_i}$ realisations. Y subtracts this. G adds extend once per distinguished triple and U adds n3 once per distinguished triple. No ordering factor occurs.
5. **T and B.** A face of degree $c$ contributes C at each of its $c$ blocks and loses it $c$ times in T. For spread$(c,j)$, $j<n-3-c$, B counts ordered face pairs with the second degree at least $n-3-j$. Their shared pair $p$ has at least $1+(n-3-j)$ present completions, so $t_p\le j$. For the first face in a given block these pairs are distinct. Hence T subtracting $c$ per eligible pair suffices. The comparison generates the ordered face pairs directly, including repeated degree values at different face positions.
6. **B and Z.** At a block with face degrees $c_i$, let $z_k$ count outsiders giving $k$ extensions. Three extensions force the fourth because the three tested faces contain every pair. The totals $\sum_i(c_i-1)=\sum_k k z_k$ agree, cancelling rank. At each positive threshold, mint adds the indicator for $z_4$ and subtracts that for $\min_i(c_i-1)$. Likewise maxt adds that for $\max_i(c_i-1)$ and subtracts that for $n-4-z_0$. These changes are nonpositive since every all-face extension extends each face, and every face extension extends at least one. All three threshold price families (spread, mint and maxt) and bound are checked for sign in [minima](ci/check.py#L301-L326).
7. **U with Z, P and G.** Choose a block inside a six-set. For each of the two remaining vertices count the single-vertex replacements that still give a block. This gives the two sig indices. In the generator's graph these are the two endpoint degrees minus one in reverse order. Z subtracts one per unordered pair of actual outsiders. For n4, P subtracts $\binom{t_p}{i}\binom{n-2-t_p}{4-i}$, counting six-sets with $i$ missing completions at $p$. For f5, every five-set has $n-5$ extensions. The checker computes its canonical hole mask by minimising over all 120 permutations. Finally F in G counts blocks in each five-set and B subtracts $n-4$ per block.

This leaves the [combination of minima](ci/check.py#L327-L346). There is one T and Y per triple and one B and Z per block. The number of blocks is between zero and $\binom n4$, so $\binom n4\min(0,B_*+Z_*)$ is a lower bound regardless of the signs or whether the two minima are attained together.

## Replaying the comparison

From the repository root, using only the Python standard library, run

```sh
python3 -IB ci/coefficients.py --jobs 3
```

Omit `--jobs 3` for one process. Both versions use the same integer comparisons and reject eight sign errors. The last line of a full run must say `Complete replay of 942,162 rows.` The older command `python3 -B -O ci/coefficients.py` still works. The isolated command above loads the two local modules from the script's own directory.

A reviewer with a short time window can split the work. Each part is independent. For example, run `python3 -IB ci/coefficients.py --part 21V` for just the 324,708 point rows at order 21. The 15 invocations below cover the entire comparison once. Run them separately or as a loop.

```sh
for part in U 20G 21G 20V 21V 20P 21P 20T 21T 20Y 21Y 20B 21B 20Z 21Z
do
  python3 -IB ci/coefficients.py --part "$part" || exit 1
done
```

Each part checks its own row count against the table. An individual invocation reports only the selected parts. Part U includes both six-point comparisons and all eight sign controls. The other parts need neither the six-point catalogue nor a preceding run.

### A second enumeration of the six-point catalogue

In the comparison model, [independent_reps](ci/coefficients.py) traverses the labelled masks using the cycle $(0\,1\,2\,3\,4\,5)$ and the swap $(0\,1)$. Their conjugates give every adjacent swap, and their inverses are positive powers. Hence reachability is precisely isomorphism under vertex permutations. Starting each traversal at the least unseen mask gives the minimum of each orbit. The two ten-bit lookup tables per generator permute the two halves of the twenty input bits into disjoint sets of output bits.

The scoring code still uses [all 720 relabellings](ci/squares.py). We compare the **ordered lists of minima**, then use the second list for the incidence side of U. All 1,048,576 labelled masks give 2,136 classes. The two methods are in the same submission. A separate referee implementation remains a separate check.

The square terms are tested separately in [identities.py](ci/identities.py). The bounds 53 and 62 and the earlier packing and deletion results are inputs, as detailed in the [original guide](REVIEW-vghzyx.md).

Written by Javi Lopez with OpenAI Codex.
