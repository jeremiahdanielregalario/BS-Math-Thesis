---
tags: ["thesis/chapter"]
chapter: "1"
aliases: ["Chapter 1"]
---

# Chapter 1: Introduction

Subduction zones are convergent plate boundaries where one tectonic plate descends beneath another into the mantle. They concentrate many processes that control the long-term thermal, mechanical, and chemical evolution of continents and oceans: slab dehydration and fluid release, arc magmatism, metamorphism, seismicity, and intense mantle flow in the so-called *mantle-wedge* above the subducting slab ([[Zhong2015|Zhong, 2015]]).

![[Figures/subductionzone.png|384]]

**Figure 1.1:** Schematic cross-section of a subduction zone. The diagram illustrates the subducting tectonic plate descending into the mantle, which mechanically drives the induced mantle-wedge flow and contributes to arc magmatism. Figure modified from ([[vanKekenWilson2023I|van Keken & Wilson, 2023]]). ^fig-subduction-zone

Understanding the patterns of mantle-wedge flow and temperature is fundamental for interpreting volcanic arc locations, the depth distribution of earthquakes, and the transport of volatiles into the deep Earth. From a mathematical modeling perspective, these dynamics are governed by the coupled Stokes equations (for momentum and incompressibility) and the heat equation (for advection-diffusion). As highlighted by ([[WilsonVanKeken2023II|Wilson & van Keken, 2023]]), while modern computational models can predict the dynamic structure of these zones with high numerical precision, precision alone does not guarantee physical accuracy or applicability. Consequently, Finite Element Methods (FEM) have become the standard numerical approach. FEM naturally handles complex wedge geometries, allows for local mesh refinement near critical computational areas (such as the slab-wedge coupling depth), and provides a rigorous mathematical framework for verifying solutions to these highly coupled partial differential equations.

The dynamics of mantle-wedge flow depend sensitively on parameters such as slab geometry (dip and curvature), plate ages, rheology (temperature- and stress-dependent viscosity), and thermal boundary conditions. Carefully formulated finite element models allow researchers to systematically investigate these nonlinearly coupled systems. However, to ensure these models are reliable, it is imperative to distinguish between verification (solving the equations correctly) and validation (ensuring the equations represent reality) ([[vanKekenWilson2023III|van Keken & Wilson, 2023]]). Specifically, robust numerical models enable us to:

1. test how varying initial conditions and physical parameters shape temperature and flow fields in the mantle-wedge,
2. quantify numerical uncertainties through systematic benchmark tests and mesh-convergence studies, particularly addressing mathematical singularities at the kinematic coupling point, and
3. compare mathematical predictions against geophysical and petrological observations, such as surface heat flow and volcanic front locations.

Recent reviews and benchmark studies highlight these best practices for constructing, verifying, and validating FEM subduction-zone models, providing a foundational methodology that can be adapted to specific regional geometries.

The Philippine archipelago lies within a complex plate-boundary setting where multiple trenches and arcs bound the Philippine Mobile Belt. Important subduction systems around the Philippines include (but are not limited to) the Manila Trench (west of Luzon), the Philippine Trench and East Luzon Trough (east of Luzon), and southern trenches such as the Negros, Sulu, and Cotabato trenches.

These subduction zones exhibit diverse polarities, slab dips, and trench ages, producing a rich variety of mantle-wedge geometries across the country. This profound variation makes the Philippines an ideal natural laboratory to study how regional differences in subduction parameters control mantle-wedge flow. Applying rigorously verified FEM techniques to this region is of clear societal interest, as the resulting mechanical profiles relate directly to volcanic hazards, seismicity, and tsunami potential in a densely populated area.

The primary objective of this thesis is to study and implement the finite element method to approximate the governing partial differential equations of mantle-wedge flow, specifically focusing on the Batchelor cornerflow model to simulate subduction kinematics, with an application to the Philippine region. In particular, we aim to achieve the following:

1. **Compute Analytical Solutions:** Derive and compute the exact analytical solution for a simple mantle-wedge geometry with an arbitrary wedge opening angle. This provides a mathematically rigorous baseline for subsequent numerical validation.
2. **Study and Implement FEM:** Develop a finite element approximation of the governing incompressible Stokes equations for the Batchelor cornerflow problem using `FreeFEM++`. Conduct numerical error analysis by verifying the computational results against the derived analytical solutions.
3. **Incorporate Complex Geometries:** Adapt the verified numerical framework to simulate localized mantle flow in the Philippine Trench. This involves utilizing 2D cross-sections and constructing a 3D volumetric mesh of the Philippine Sea Plate Slab derived from empirical geological data (e.g., USGS Slab2) to demonstrate the adaptability and stability of the numerical solver when applied to highly irregular, natural subduction geometries.

To contextualize the scope of this research as requested by the evaluation committee, it is important to delineate the author's original contributions from the foundational, expository elements of the text. Chapters 2, 3, and 4, along with the foundational 2D verification benchmarks in Chapter 5, constitute a comprehensive mathematical and computational exposition of the Finite Element Method applied to classical fluid dynamics and Batchelor cornerflow solutions. While these sections adapt well-established theoretical frameworks to build a verified baseline script in `FreeFEM++`, the core novelty and primary contribution of this thesis lie in the scaling and implementation of these methods to realistic, highly irregular tectonic boundaries, with local regional application (Philippines). Specifically, the processing of raw empirical structural data from the USGS Slab2 dataset, the generation of a customized, fully three-dimensional volumetric mesh of the Philippine Sea Plate Slab, and the subsequent 3D mantle flow simulations represent original work conducted independently by the author to address a prominent gap in high-resolution geodynamic modeling for the Philippine Mobile Belt.

This thesis is organized as follows: Chapter 2 introduces the necessary mathematical preliminaries, namely Lebesgue integration, $L^p$ spaces and weak derivatives, vector calculus operators, Sobolev spaces, and the linear partial differential equations and boundary conditions used throughout. Chapter 3 outlines the numerical framework, detailing the Finite Element Method (FEM) used to discretize and solve these continuous models. Chapter 4 presents Batchelor's cornerflow model, deriving the exact analytical solution for an arbitrary wedge angle and the mixed weak formulation of the Stokes problem. Chapter 5 presents the finite element approximation and numerical results, including the verification of our computational solver against Batchelor's analytical cornerflow solutions across various wedge geometries and the extension to realistic 2D and 3D geometries of the Philippine Sea Plate slab. Finally, Chapter 6 summarizes the main findings of this study and outlines potential avenues for future research.

---
[[Home]] · [[2 Preliminaries]] →
