---
tags: ["thesis/theorem"]
number: "2.2"
chapter: "[[2 Preliminaries]]"
section: "[[2.3 Lp Spaces and Weak Derivatives]]"
aliases: ["Theorem 2.2", "Lebesgue Dominated Convergence Theorem"]
---

> [!theorem] Theorem 2.2 (Lebesgue Dominated Convergence Theorem)
> Let $\{f_n : \Omega \to \mathbb{R}\}$ be a sequence of measurable functions on $\Omega$. Suppose that there exists an integrable function $g: \Omega \to [0, \infty]$ such that $|f_n| \leq g$ on $\Omega$ for all $n$. If $f_n \to f$ pointwise on $\Omega$, then $f: \Omega \to \mathbb{R}$ is integrable and
>
> $$
> \lim_{n \to \infty} \int_\Omega f_n = \int_\Omega f = \int_\Omega \lim_{n \to \infty } f_n.
> $$
