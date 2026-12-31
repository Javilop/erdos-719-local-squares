# Local squares and tetrahedron packings

Javi Lopez · 19 December 2026

[Article](paper.pdf) · [Source](paper.tex) · [Exact counts](counts.txt) · [Certificates](data/) · [Verification workflow](.github/workflows/verify.yml)

For $n=20$ and $21$, every family of $h$ triples on $n$ points satisfies

$$h-3m\le T_n,$$

where $m$ is the maximum number of tetrahedra with no common triple between any two, and $T_n$ is the maximum size of a tetrahedron-free family. Taking these tetrahedra together with the unused triples gives a partition into at most $T_n$ complete three-graphs. Together with the preceding results this proves the rank-three case of [Erdős Problem 719](https://www.erdosproblems.com/719) through order 21.

The proof bounds increments of $T_n$ without assuming the exact Turán numbers. Its second ingredient is a pair of finite sums of squares. A local score on six points remembers what happens when two extensions of a fixed pair or four-set overlap. This retains the exact multiplicities at the orders considered.

[Lean proofs of both square identities](SQUARES.md) cover arbitrary signed scores. An exact polynomial comparison checks the square terms on every six-point type and all seventeen certificates.

## One incidence argument for orders 18 to 21

The [counting guide](REVIEW-vghzyx.md) and a [second calculation](crosscheck/README.md) cover all 32 cases, including the two earlier papers on orders 18 and 19. The new calculation enumerates the orbits of six-point systems from two permutation generators. It checks every local minimum and strict comparison from the published multipliers. The earlier order and covering inputs are still necessary.

[Nine test families with four to eight inactive points](INACTIVE.md) cover the lower active counts for an independent test of the local rules.

## Reproduce the arithmetic

Use Python 3.11 or later with only its standard library. The checker uses integers and exact fractions. It requires neither an optimizer nor a computer algebra package.

```sh
python3 -B -O ci/check.py > reproduced.txt
diff -u counts.txt reproduced.txt
python3 -B -O ci/identities.py
python3 -B -O ci/negative.py
```

- [check.py](ci/check.py) verifies the increment calculation and all seventeen certificates. It checks signs and the allowed indices, recomputes all local minima and compares the integer totals with the published ones.
- [squares.py](ci/squares.py) enumerates 2,136 six-point classes, covers all $2^{20}$ labelled masks and evaluates the square contributions. Equation signs, overlap factors and conventions are given in Section 5.
- [identities.py](ci/identities.py) checks the three designs, tests the counting identities on six families of triples, and directly expands the squares on four smaller examples.
- [negative.py](ci/negative.py) runs eighteen corruptions per certificate, including invalid signs and dimensions, altered totals and damaging square coefficients. Each case must fail at the expected check.

The [Actions workflow](.github/workflows/verify.yml) runs these checks and records the commit, the file digests and the numerical output. The proof combines the written arguments in the paper with exact finite computation. The examples and rejection tests are additional controls.

## Earlier results

- [The nineteen-point theorem](https://github.com/Javilop/erdos-719-nineteen-vertices/blob/b9c26cf31c2e40dca69eea3b9721cdb42f305949/paper.pdf) starts the induction. Section 3 of that paper proves the partial-design estimate for eighteen active points. Sections 4 through 6 give the incidence counts adapted here.
- [The sampling lemma in the seventeen-point article](https://github.com/Javilop/erdos-719-seventeen-vertices/blob/ed187f2bf4c99ca72d9026d00aef84598599d596/paper.pdf) proves the weighted packing bound for a complete Steiner quadruple system.
- [Theorem 1 on deleting ten triples](https://github.com/Javilop/erdos-719-twenty-one/blob/dcefb839b33b163effcc9dcff3b4b9c95b03f050/paper.pdf) supplies a maximum packing whose deletion leaves a pair cover of the required size. We use this result only for links with packing number at most ten.

The cited papers have their own computational dependencies. The link argument builds on work by [C. Davis and contributors](https://github.com/1337isnot1337/solved-conjectures/blob/9a18b679ae4035ffba65a6470a998b47b4fe9e46/research/erdos-719-clique-decomposition/LINK-REDUCTION.md).

## Attribution and licensing

Javi Lopez used OpenAI Codex extensively in the research, proof development, coding, testing and writing. The paper, original exposition and data are [CC BY 4.0](LICENSE-DATA). The original verification code is [MIT](LICENSE). See the [source notes](THIRD-PARTY-NOTICES.md).
