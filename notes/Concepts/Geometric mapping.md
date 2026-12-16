---
tags: ["thesis/concept"]
defined-in: "[[3.1 Domain Discretization]]"
aliases: []
---

# Geometric mapping

> [!quote] From [[3.1 Domain Discretization]]
> In practice, mesh cells typically possess simple shapes. To formalize this, we define a *[[Polyhedron|polyhedron]]* in $\mathbb{R}^n$ as a bounded, closed geometric region whose boundary is formed by the intersection of a finite number of flat hyperplanes (dimension $n-1$). For instance, in two dimensions, these polyhedra are simply polygons such as triangles or quadrilaterals. To streamline computational implementation, we assume that all mesh cells in $\mathcal{T}_h$ are generated from a fixed reference polyhedron $\widehat{K} \subset \mathbb{R}^n$. This generation is achieved through a ***geometric mapping*** ${T}_K : \widehat{K} \to K$, which is a bijection that transforms the local coordinates of the reference element into the global coordinates of the physical mesh cell $K$. To ensure that the generated mesh cell is valid (meaning it does not fold, self-intersect, or degenerate into a lower-dimensional shape) the mapping ${T}_K$ must be continuously differentiable, and its Jacobian determinant must remain strictly positive everywhere in $\widehat{K}$, i.e.,
