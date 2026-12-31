# Why the six-point square penalty is valid

The two identities in [§5](paper.tex#L265-L329) now have proofs in Lean. They hold for arbitrary signed integer scores on the extensions of a fixed root. They apply to every hole pattern at orders 20 and 21. The paper and the seventeen certificates are unchanged.

## Proof map

1. [Square719.sum_scatter](squares/SixSupport.lean#L26) counts an ordered product on two supports. Write $D$ for their union. The number of six-sets containing $D$ is $\binom{n-|D|}{6-|D|}$. If this number times the local weight is $K$ for each ordered product, the total is $K$ times the square of the sum of the scores. The lemma uses Mathlib's exact count of the supersets of a fixed set.
2. [W2](squares/SixPairs.lean#L73) instantiates the count for a two-point root and all disjoint two-point extensions at every $n\ge6$. Equal, intersecting and disjoint extensions have union with the root of size 4, 5 and 6. [pair_factors](squares/SixPairs.lean#L22) proves the respective weights $2,n-4,(n-4)(n-5)$ give $K=(n-4)(n-5)$. [pair_formula](squares/SixFlags.lean#L34) restricts both loops to the six points.
3. [W4](squares/SixQuads.lean#L57) allows any indexed family of four-point roots. Index the allowed ordered lists globally, using separate indices for equal supports with different orders. A list contributes exactly when its support is in the six-set. [quad_formula](squares/SixFlags.lean#L25) gives the summand $a_x^2+a_y^2+2(n-5)a_xa_y$ on its two complementary points. [quad_factors](squares/SixQuads.lean#L23) proves $K=n-5$.
4. [six_lower](squares/SixPrices.lean#L36) proves the sign needed by [the numerical checker](ci/check.py#L295-L300). Let the base score on $S$ be $b(S)$. If $b(S)-\sum_i c_i W_i(S)\ge m$ on every six-set and the multipliers are nonnegative, then $\sum_S b(S)\ge\binom n6m$. The local values $W_i(S)$ may be negative. Only their totals have a sign.

Here the root scores depend only on holes inside the root and a single extension. Thus the same score is used in every six-set containing that support. For a pair root, take the increasing order of the two vertex labels. The nine-coordinate rule is symmetric. The three-coordinate rule changes sign in both factors when the pair is reversed, as proved in [flip](squares/SixFlags.lean#L14). For a list of four, the six entries of its bit index refer to **positions in that list**, so relabelling vertices preserves them. All allowed lists occur, and switching the complementary points leaves their polynomial invariant. This explains why one labelled representative per orbit suffices.

## Connecting the code to the identities

[polynomial.py](squares/polynomial.py) compares two expansions. The formula side handles holes as sets, reverses each root pair and enumerates **unordered** pairs of extensions, doubling unequal terms. For four points it groups the omitted vertices according to whether the complementary triple is a hole, and freely permutes the two groups. The other side reads the product counts returned by [the original evaluator](ci/squares.py). Each variable is a coordinate of a free vector. The comparison groups commutative monomials by channel and support size before substituting any prices.

The orbit partition obtained with two generators agrees with direct enumeration by all 720 permutations. Over the 2,136 representatives there are 397,500 nonzero grouped coefficients across 16 channel and size combinations. The final comparison substitutes the 164 vectors of the seventeen certificates one at a time in the literal formula and compares each complete price with the program. All 36,312 prices agree.

This last comparison is a finite Python check. Lean proves the universal identities and their sign consequence. The previous-order theorem, deletion result and sampling bounds remain separate inputs to the full packing theorem. See [the dependency guide](REVIEW-vghzyx.md#inputs-to-the-comparison).

## Replay

From the repository root with Python 3.11 or later and the Lean release in [lean-toolchain](squares/lean-toolchain), run

~~~sh
python3 -IBS squares/polynomial.py
python3 -uIBS squares/replay.py
~~~

The second command fetches [pinned dependencies](squares/revisions.txt) in a temporary directory, builds the six modules sequentially, checks the 16 axiom reports, invokes Lean's fresh kernel replay and tries eight separate changes to weights, signs and scores. The original source must pass and every change must fail to type-check. No input from a private workspace is needed. The [public workflow](.github/workflows/squares.yml) runs both commands.

Javi Lopez used OpenAI Codex to develop these proofs, checks and notes. The dependency fetcher adapts the author's [replay script for #332](https://github.com/Javilop/erdos-332-syndetic-completeness/blob/70ea42ced850dceda8397a54a5ed082d70677005/verify.py).
