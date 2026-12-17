---
tags: ["thesis/concept"]
defined-in: "[[5.3 Discretization and Matrix Assembly]]"
aliases: []
---

# Threshold partial pivoting

> [!quote] From [[5.3 Discretization and Matrix Assembly]]
> Crucially, UMFPACK does not assume that the non-zero pattern of the matrix is structurally symmetric, making it highly robust for general fluid dynamics problems. To handle the indefiniteness and the zero pressure block of the Stokes system, UMFPACK utilizes ***threshold partial pivoting***. When the factorization algorithm reaches the zero block, it does not attempt to pivot on the diagonal; instead, it dynamically searches the off-diagonal entries (within the dense frontal matrices corresponding to $B$ and $B^\top$) to locate numerically stable, non-zero pivots. From an algebraic perspective, the zero diagonal block can be eliminated through the *[[Schur complement|Schur complement]]*. Solving the first block row of [[5.3 Discretization and Matrix Assembly#^eq-saddle-point-system|(5.3)]] for $\bar{w} = A^{-1}(f - B^\top \bar{p})$ and substituting into the second gives
