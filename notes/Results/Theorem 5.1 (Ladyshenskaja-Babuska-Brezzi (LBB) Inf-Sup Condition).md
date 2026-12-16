---
tags: ["thesis/theorem"]
number: "5.1"
chapter: "[[5 FEM Approximation and Results]]"
section: "[[5.3 Discretization and Matrix Assembly]]"
aliases: ["Theorem 5.1", "Ladyshenskaja-Babuska-Brezzi (LBB) Inf-Sup Condition"]
---

> [!theorem] Theorem 5.1 (Ladyshenskaja-Babuška-Brezzi (LBB) Inf-Sup Condition)
> Let $V_h$ be the discrete velocity space and $Q_h$ be the discrete pressure space. For the mixed finite element approximation of the incompressible Stokes problem to be stable, well-posed, and free of spurious modes, there must exist a positive constant $\beta > 0$, independent of the local mesh size $h$, such that:
>
> $$
> {\inf_{q_h \in Q_h \setminus \{0\}} \sup_{v_h \in V_h \setminus \{0\}} \frac{\int_\Omega q_h (\nabla \cdot v_h)}{\|v_h\|_{V} \|q_h\|_{Q}} \ge \beta.} \tag{5.2}
> $$
