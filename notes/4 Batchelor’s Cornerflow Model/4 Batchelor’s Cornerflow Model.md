---
tags: ["thesis/chapter"]
chapter: "4"
aliases: ["Chapter 4"]
---

# Chapter 4: Batchelor’s Cornerflow Model

This chapter presents the foundational physical and mathematical framework of an idealized $n$-dimensional Stokes flow on a corner geometry established by Batchelor (1967), known as the Bathelor's cornerflow model. We detail the analytical derivation of this system by employing Clairaut's theorem and introducing a two-dimensional scalar stream function to satisfy the mass conservation constraint, which successfully reduces the governing partial differential equations to a single biharmonic equation. Finally, the chapter transitions from the continuous analytical model to the numerical preparation required for finite element discretization by deriving the mixed weak form.

![[Figures/corrected-13.png|700]]

**Figure 4.1:** (a) Schematic representation of a natural subduction zone, highlighting the descending slab and the induced mantle-wedge circulation. (b) The idealized mathematical formulation of Batchelor's cornerflow model, defining the semi-infinite fluid domain bounded by a stationary overriding plate and a subducting slab moving at a constant kinematic velocity $\mathrm{U}$ with a dip angle $\alpha$. ^fig-semi-infinite

In a subduction zone, mantle flow is predominantly driven by the kinematic motion of the descending slab, which entrains the adjacent mantle wedge and induces a convective cornerflow. Predicting the physical state of subduction zones via a kinematic-dynamic approach requires solving a coupled system of equations. By applying conservation of momentum and mass, and imposing several simplifying assumptions, we arrive at the nondimensional Stokes equation [[#^eq-stokes|(4.1)]] and the incompressibility constraint [[#^eq-incomp|(4.2)]]:

$$
-\nabla \cdot \left(2 \eta \varepsilon( u) \right) + \nabla p = f, \tag{4.1}
$$
^eq-stokes

$$
\nabla \cdot  u = 0, \tag{4.2}
$$
^eq-incomp

where $u$ represents the velocity field, $p$ is the dynamic pressure, $\eta$ is the dynamic viscosity. Here, $\varepsilon(u) = \frac{1}{2}\left(\nabla u + \nabla u^\top\right)$ denotes the symmetric strain rate tensor (or rate-of-deformation tensor), which represents the symmetric component of the fluid velocity gradient and mathematically describes the fluid's rate of localized shear and stretching.

The Stokes equation effectively balances viscous, pressure, and buoyancy forces within the mantle. In subduction environments, both viscosity and buoyancy are inherently dependent on temperature and material composition. By defining the slab motion as a kinematic boundary constraint at the wedge base, we can temporarily neglect thermal buoyancy ($f = 0$). Realistically, the Earth's mantle exhibits a highly complex, non-linear rheology where viscosity is strongly dependent on local temperature, pressure, and strain rates. However, to validate our numerical framework against an exact theoretical benchmark, we initially assume an *[[Isoviscous rheology|isoviscous rheology]]*. This assumption simplifies the model by treating the dynamic viscosity as perfectly uniform and constant throughout the entire mantle wedge domain. By applying this isoviscous assumption and normalizing the constant viscosity ($2\eta = 1$), the general momentum and mass conservation equations decouple from the energy equation and simplify into the classic linear Stokes flow:

$$
\begin{align*}
-\nabla \cdot \varepsilon( u) +  \nabla p &= 0 \quad \text{in } \Omega, \tag{4.3} \\
\nabla \cdot  u &= 0 \quad \text{in } \Omega. \tag{4.4}
\end{align*}
$$
^eq-momentum

This highly idealized scenario allows us to validate our numerical Stokes implementation against the analytical solution derived by Batchelor (1967) ([[batchelor2000introduction|Batchelor, 2000]]).

## Sections
- [[4.1 Derivation of Analytical Solution]]
- [[4.2 Derivation of the Mixed Weak Form]]

---
← [[3.4 Application - 2D Poisson Problem]] · [[Home]] · [[4.1 Derivation of Analytical Solution]] →
