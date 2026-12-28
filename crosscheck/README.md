# Recounting the local inequalities at orders 18 to 21

[The counting guide](../REVIEW-vghzyx.md) gives the double counts, sign conventions and assumptions. This directory tests their finite arithmetic using Python 3.10+ and the standard library. Run from the repository root with assertions enabled.

~~~sh
python3 -IB crosscheck/recount.py
python3 -B crosscheck/controls.py
~~~

Compare the first output with [expected.txt](expected.txt). Each line after the design records the order, number of active points, six contributions, their sum and its excess over the target. In sequence the contributions count five-sets, individual points, pairs, both triple records, block terms and six-sets. There are 7, 8, 8 and 9 cases respectively. The second program changes one recorded minimum or total at each order and requires the corresponding failure. It changes no file.

The second calculation uses the multipliers directly. It recovers the orbit partition of labelled masks by traversing the images under a cycle and a transposition of two consecutive letters. These generate all permutations, since conjugating the transposition by powers of the cycle gives the adjacent swaps. The code checks that the 1,048,576 six-point masks give 2,136 orbits. It evaluates square terms by Gram matrices and recomputes the incidences, the partial design and the individual minima. Only then does it compare them with the stored values. It imports no part of the original verifier. OpenAI Codex prepared this calculation with access to the first implementation. It is an additional computational check, with no claim of independent human review.

## Data

The files in `earlier/18` and `earlier/19` are unchanged copies of the tables by Javi Lopez, copyright 2026, [CC BY 4.0](../LICENSE-DATA), from [order 18](https://github.com/Javilop/erdos-719-eighteen-vertices/tree/46fff23656a2c482f2744aa02895f6ebc2172127/data) and [order 19](https://github.com/Javilop/erdos-719-nineteen-vertices/tree/9c4a8d0f310d3dedb30f5b7d1ee393525d0ee2f4/data). Orders 20 and 21 use the [original files in this repository](../data). All are covered by the [manifest](../SHA256SUMS).
