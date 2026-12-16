---
tags: ["thesis/concept"]
defined-in: "[[5.3 Discretization and Matrix Assembly]]"
aliases: ["schur complement matrix"]
---

# Schur complement

> [!quote] From [[5.3 Discretization and Matrix Assembly]]
> Crucially, UMFPACK does not assume that the non-zero pattern of the matrix is structurally symmetric, making it highly robust for general fluid dynamics problems. To handle the indefiniteness and the zero pressure block of the Stokes system, UMFPACK utilizes *[[Threshold partial pivoting|threshold partial pivoting]]*. When the factorization algorithm reaches the zero block, it does not attempt to pivot on the diagonal; instead, it dynamically searches the off-diagonal entries (within the dense frontal matrices corresponding to $B$ and $B^\top$) to locate numerically stable, non-zero pivots. From an algebraic perspective, the ability of the direct solver to resolve the zero diagonal block depends on the properties of the ***Schur complement matrix***.
