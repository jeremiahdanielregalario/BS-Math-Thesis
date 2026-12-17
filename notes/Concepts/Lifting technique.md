---
tags: ["thesis/concept"]
defined-in: "[[4.2 Derivation of the Mixed Weak Form]]"
aliases: []
---

# Lifting technique

> [!quote] From [[4.2 Derivation of the Mixed Weak Form]]
> To restore the symmetric vector space structure required by the Galerkin framework, we apply a so-called ***lifting technique*** ([[ern2004theory|Ern & Guermond, 2004]]) where we invoke the property of the affine space $X$ which guarantees the existence of a continuous lifting function $\widetilde{u}\in X$ such that $\widetilde{u} = g$ on $\Gamma$, provided $g$ is the trace of an $H^1$ function. For Batchelor's problem this fails at the apex, where $g$ jumps from $\mathrm{U}$ to $0$; the argument here applies to data in which the jump is smoothed over a small neighbourhood of the apex, as the discrete boundary data effectively is (Section [[5.4 Batchelor's Model on Varying Wedge Angle#5.4.5 Mesh Refinement and the Corner Singularity|5.4.5]]). We then decompose the target velocity field $u$ into a homogeneous component $w$ and the fixed lifting extension:
