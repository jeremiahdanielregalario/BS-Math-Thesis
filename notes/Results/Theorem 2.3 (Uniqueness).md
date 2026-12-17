---
tags: ["thesis/theorem"]
number: "2.3"
chapter: "[[2 Preliminaries]]"
section: "[[2.3 Lp Spaces and Weak Derivatives]]"
aliases: ["Theorem 2.3", "Uniqueness"]
---

> [!theorem] Theorem 2.3 (Uniqueness)
> Let $\Omega \subseteq \mathbb{R}^n$ be open and $u \in L^1_\text{loc}(\Omega)$. If $u$ has a weak $\alpha$-th partial derivative, then it is unique up to a set of measure zero.

> [!proof]+ Proof
> Let $v_1, v_2 \in L^1_\text{loc} (\Omega)$ be two weak $\alpha$-th partial derivatives of $u$. By definition, we have
>
> $$
> \int_\Omega v_1 \varphi  = (-1)^{|\alpha|} \int_{\Omega} u \partial^{\alpha} \varphi = \int_{\Omega} v_2 \varphi, \quad \forall \varphi \in C^\infty_0 (\Omega).
> $$
>
> Rearranging this yields $\int_\Omega (v_1 - v_2) \varphi = 0$ for all $\varphi \in C^\infty_0 (\Omega)$. By the vanishing integral property (Lemma [[Lemma 2.1 (Vanishing Integral)|2.1]]), it follows that $v_1 - v_2 = 0$ a.e. in $\Omega$. Thus, $v_1 = v_2$ in $L^1_\text{loc} (\Omega)$, confirming uniqueness.
