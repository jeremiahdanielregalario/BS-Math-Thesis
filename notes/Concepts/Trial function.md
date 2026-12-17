---
tags: ["thesis/concept"]
defined-in: "[[3.3 Numerical Implementation]]"
aliases: []
---

# Trial function

> [!quote] From [[3.3 Numerical Implementation]]
> Building upon the discrete function spaces defined in the previous section, we now construct the finite element approximation. Formally, the Finite Element Method (FEM) approximates the exact solution $u$ by a discrete ***trial function*** $\hat{u}$, which resides in a finite-dimensional function space ($V_h \subset V$) defined over the mesh $\mathcal{T}_h$. In our 1D Poisson example, we take $V_h$ to be the continuous piecewise polynomials of degree $k$ on $\mathcal{T}_h$ that vanish at $x = 0$, i.e. $V_h := \{ v \in V : v|_K \in \mathbb{P}_k(K) \text{ for all } K \in \mathcal{T}_h \}$. Figure [[3.3 Numerical Implementation#^fig-shape-functions|3.6]] shows the bases for $k = 1$ and $k = 2$; the stiffness matrix below is assembled for $k = 1$. Let $\{\phi_1,\ldots,\phi_N\}$ be the basis of $V_h$ where $N$ denotes the number of degrees of freedoms of our mesh.
