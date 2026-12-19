# Sources and scope

The article cites Erdős's formulation of the problem of Erdős and Sauer and the link reduction by C. Davis and contributors. The earlier theorems used in the proof are listed in the [README](README.md).

The cyclic lower bound, Turán's graph theorem and complete Steiner quadruple systems are classical. The use of local sums of squares has precedents in flag algebras. We cite [A. A. Razborov's work on forbidden four-point configurations](https://people.cs.uchicago.edu/~razborov/files/turan.pdf). Section 5 gives the precise expansions used in the certificates.

The incidence counts and parts of the checking code adapt Javi Lopez's [nineteen-point calculations](https://github.com/Javilop/erdos-719-nineteen-vertices/tree/b9c26cf31c2e40dca69eea3b9721cdb42f305949). The sampling constructions are taken from the same article. That work uses the same MIT license for the original code and CC BY 4.0 for the text and data.

HiGHS through SciPy was used to find multipliers for the inequalities. The proof checker needs only exact arithmetic and the Python standard library. The repository distributes no solver.
