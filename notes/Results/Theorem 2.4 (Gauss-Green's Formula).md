---
tags: ["thesis/theorem"]
number: "2.4"
chapter: "[[2 Preliminaries]]"
section: "[[2.5 Integer-order Sobolev Spaces]]"
aliases: ["Theorem 2.4", "Gauss-Green's Formula"]
---

> [!theorem] Theorem 2.4 (Gauss-Green's Formula)
> Let $\Omega \subseteq \mathbb{R}^d$ be a bounded Lipschitz domain (see Section [[3.1 Domain Discretization|3.1]]) and $u, v \in H^1 (\Omega)$ and let $\hat{n} =\begin{bmatrix} n_1 & \cdots & n_d \end{bmatrix}^\top \in \mathbb{R}^d$ be the outward-pointing unit normal vector to the boundary $\partial \Omega$. Then, for any spatial direction $i \in \{1, \dots, d\}$,
>
> $$
> \int_\Omega (\partial_i u) v  = -\int_\Omega u \partial_i v  + \int_{\partial \Omega } u n_i v .
> $$
