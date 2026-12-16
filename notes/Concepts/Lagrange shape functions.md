---
tags: ["thesis/concept"]
defined-in: "[[3.3 Numerical Implementation]]"
aliases: []
---

# Lagrange shape functions

> [!quote] From [[3.3 Numerical Implementation]]
> where $\hat{u}_j$ approximates the solution at the $j$-th nodal point of the mesh. In this work, we employ ***Lagrange shape functions*** for $\phi_j(x)$. A Lagrange shape function is defined as a piecewise polynomial over an element that equals $1$ at its corresponding nodal point and $0$ at all other nodes associated with the degrees of freedom. Furthermore, these functions satisfy the partition of unity property, meaning $\sum_j \phi_j(x) = 1$ everywhere in the domain (see Figure [[3.3 Numerical Implementation#^fig-shape-functions|3.6]]). By choosing Lagrange shape functions, the coefficients $u_j$ in Equation [[3.3 Numerical Implementation#^eq-femrep|(3.8)]] directly represent the actual values of the approximate solution at the nodal points, contrasting with other basis choices where coefficients might merely act as interpolation weights.
