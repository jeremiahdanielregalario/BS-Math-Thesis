---
tags: ["thesis/chapter"]
chapter: "5"
aliases: ["Chapter 5"]
---

# Chapter 5: FEM Approximation and Results

This chapter approximates the isoviscous Stokes problem of Chapter [[4 Batchelor’s Cornerflow Model|4]] with the finite element method and presents the results. We first discretize the computational domain, define the Taylor–Hood finite element spaces, and assemble the resulting block linear system in FreeFEM++. We then solve Batchelor's cornerflow problem for several wedge angles, compare the numerical solutions with the exact solution, and study how the error behaves under mesh refinement (Section [[5.4 Batchelor's Model on Varying Wedge Angle|5.4]]). Finally, we apply the solver to geometries derived from the Philippine Sea Plate slab in two and three dimensions.

## Sections
- [[5.1 Computational Domain and Spatial Discretization]]
- [[5.2 Finite Element Space]]
- [[5.3 Discretization and Matrix Assembly]]
- [[5.4 Batchelor's Model on Varying Wedge Angle]]
- [[5.5 Application - Mantle-Wedge Dynamics in Philippine Subduction Zone]]

---
← [[4.2 Derivation of the Mixed Weak Form]] · [[Home]] · [[5.1 Computational Domain and Spatial Discretization]] →
