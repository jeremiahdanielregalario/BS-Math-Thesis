---
tags: ["thesis/index"]
aliases: ["Index"]
---

# Finite Element Approximation of Batchelor's Cornerflow Model for Mantle-Wedge Dynamics in Subduction Zones

**Jeremiah Daniel A. Regalario** · B.S. Mathematics · Institute of Mathematics, University of the Philippines Diliman · 11 June 2026
Adviser: Rhudaina Z. Mohammad, Ph.D. · Examiner: Gervy Marie M. Angeles, Dr.rer.nat.

> [!abstract] Abstract
> Mantle-wedge flow in subduction zones governs the kinematic structures of convergent plate boundaries. Due to the complex rheology of the Earth's mantle, mathematical modeling of this phenomenon involves solving the Stokes equations for creeping, highly viscous, and incompressible fluids. In this thesis, we present a numerical approach to approximate mantle-wedge flow using the Finite Element Method (FEM). By defining the descending slab motion as a kinematic boundary constraint and temporarily neglecting thermal buoyancy under an isoviscous rheology, we simplify the system to a classic linear Stokes flow. We compute the exact analytical solution for this idealized scenario, known as Batchelor's cornerflow model. Comparisons with Batchelor's analytical solution give relative $L^2$ velocity errors below 2% for all considered wedge angles, and a mesh-refinement study shows that the remaining error is controlled by the velocity discontinuity at the wedge apex, away from which the method converges at its optimal rates. Varying the wedge angle shows that narrower wedges compress the return flow toward the trench and strengthen the pressure singularity at the apex, whose magnitude grows like the inverse square of the wedge angle, while right and obtuse wedges produce a broad circulation that reaches deep into the wedge. Building upon these fundamental insights, we extend our numerical framework to incorporate geologically realistic boundaries. We adapt the verified solver to simulate localized flow constrained by 2D empirical cross-sections and ultimately construct a fully three-dimensional volumetric model of the Philippine subduction zone using the USGS Slab2 dataset. These extensions show that the solver produces stable cornerflow solutions on the natural, curved geometry of the Philippine Sea Plate; since no exact solution exists for them, they demonstrate the method rather than validate the computed flow.

## Chapters
- [[1 Introduction|Chapter 1: Introduction]]
- [[2 Preliminaries|Chapter 2: Preliminaries]]
    - [[2.1 Notation and Conventions]]
    - [[2.2 Lebesgue Integration]]
    - [[2.3 Lp Spaces and Weak Derivatives]]
    - [[2.4 Differential Operators and Matrix Analysis]]
    - [[2.5 Integer-order Sobolev Spaces]]
    - [[2.6 Partial Differential Equations]]
- [[3 Finite Element Method|Chapter 3: Finite Element Method]]
    - [[3.1 Domain Discretization]]
    - [[3.2 Approximation of Solutions with FEM]]
    - [[3.3 Numerical Implementation]]
    - [[3.4 Application - 2D Poisson Problem]]
- [[4 Batchelor’s Cornerflow Model|Chapter 4: Batchelor’s Cornerflow Model]]
    - [[4.1 Derivation of Analytical Solution]]
    - [[4.2 Derivation of the Mixed Weak Form]]
- [[5 FEM Approximation and Results|Chapter 5: FEM Approximation and Results]]
    - [[5.1 Computational Domain and Spatial Discretization]]
    - [[5.2 Finite Element Space]]
    - [[5.3 Discretization and Matrix Assembly]]
    - [[5.4 Batchelor's Model on Varying Wedge Angle]]
    - [[5.5 Application - Mantle-Wedge Dynamics in Philippine Subduction Zone]]
- [[6 Conclusion and Recommendations|Chapter 6: Conclusion and Recommendations]]
    - [[6.1 Summary of Findings]]
    - [[6.2 Limitations]]
    - [[6.3 Recommendations]]
- [[A Code Listings|Appendix A: Code Listings]]
- [[B Additional Figures|Appendix B: Additional Figures]]

## Indexes
- [[Theorems and Results]]: 5 theorems and lemmas
- [[Glossary]]: 38 defined terms
- [[List of Figures]]: 25 figures, 5 tables
- [[List of Listings]]: 11 FreeFEM++ listings
- [[Bibliography]]: 15 references

## Using this vault
- Start here, or follow the ← → links at the bottom of each chapter and section to read in order.
- Equation, figure, theorem and citation numbers are links: click one to jump to it, hover to preview.
- Theorems and lemmas are their own notes in `notes/Results/`, embedded where they appear in the text.
- Terms defined in the thesis have notes in `notes/Concepts/`; check their backlinks to see where else they're used.
- TikZ diagrams are `tikz` code blocks: install the **TikZJax** community plugin to see them drawn.
- These notes are generated from the LaTeX source by `tools/tex2obsidian.py`. Rerun it after editing the thesis; it overwrites `notes/`.
