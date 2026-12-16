---
tags: ["thesis/concept"]
defined-in: "[[5.3 Discretization and Matrix Assembly]]"
aliases: ["frontal matrices"]
---

# Frontal matrix

> [!quote] From [[5.3 Discretization and Matrix Assembly]]
> Note that solving [[5.3 Discretization and Matrix Assembly#^eq-saddle-point-system|(5.3)]] poses significant numerical challenges. The global matrix is large, highly sparse, and indefinite. Furthermore, because of the zero block on the diagonal, naive Gaussian elimination or standard decomposition algorithms will break down entirely due to division by zero. To overcome this, FreeFEM++ defaults to utilizing `UMFPACK` (Unsymmetric MultiFrontal Package) to compute the direct factorization of the system. Developed by Davis and Duff (1997) ([[davis1997unsymmetric|Davis & Duff, 1997]]), UMFPACK employs an unsymmetric-pattern multifrontal method for sparse $LU$ factorization. Rather than operating on the entire sparse matrix globally, the multifrontal method decomposes the factorization process into a directed tree of smaller, dense submatrices known as ***frontal matrices***. This localized approach allows the solver to heavily utilize highly optimized Level 3 BLAS (matrix-matrix multiplication) routines, drastically accelerating the floating-point operations.
