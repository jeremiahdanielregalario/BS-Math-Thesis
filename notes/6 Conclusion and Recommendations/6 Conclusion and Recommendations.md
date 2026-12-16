---
tags: ["thesis/chapter"]
chapter: "6"
aliases: ["Chapter 6"]
---

# Chapter 6: Conclusion and Recommendations

This chapter summarizes the key findings of the study and evaluates the extent to which the primary research objectives were achieved. Following a synthesis of the numerical results derived from the finite element approximation of the Batchelor cornerflow model, this section presents the overall conclusions of the thesis. Finally, it outlines strategic recommendations for future research, highlighting potential expansions of the computational framework and further geophysical applications to advance the complex mathematical modeling of mantle-wedge dynamics.

The study implemented and validated a robust finite element framework to approximate mantle-wedge dynamics using Batchelor's cornerflow model. By utilizing FreeFem++, the 2D computational solver was rigorously verified against analytical solutions across acute, right, and obtuse wedge geometries, confirming its high numerical accuracy and stability. The analysis revealed that narrower mantle wedges severely compress the return flow and generate intense dynamic pressure gradients, which are geologically correlated with subduction zones of high-friction and shallow dip. Furthermore, the verified solver demonstrated exceptional adaptability when subjected to realistic boundary conditions, successfully resolving localized, non-linear mantle flow kinematics governed by empirical 2D cross-sections of the Philippine Sea Plate. The extension of this framework into a fully three-dimensional volumetric model using the USGS Slab2 dataset further validated the solver's capacity to handle the highly irregular, curvilinear topography of natural subduction zones, efficiently capturing complex spatial kinematics and localized subduction zones.

Building upon the established finite element framework, future research should transition from the idealized isoviscous assumptions by incorporating a non-linear, temperature- and stress-dependent rheology to more accurately reflect the true properties of the Earth's mantle, as provided by the Blankenbach Thermal Convection model as cited in the paper of Wilson (2023) ([[WilsonVanKeken2023II|Wilson & van Keken, 2023]]). It is highly recommended to fully couple the mechanical Stokes flow with the thermal energy equation, allowing the investigation of advective heat transport, internal heat generation, and thermal buoyancy within the subduction zone. In addition, subsequent studies could implement variable initial conditions to systematically test how varying physical parameters shape the temperature and flow fields in the mantle wedge. Finally, integrating additional petrological and geophysical observational constraints, such as surface heat flow data and volcanic front locations specific to the Philippine archipelago, would significantly enhance the validation and predictive capabilities of the constructed 3D volumetric models.

---
← [[5.5 Application - Mantle-Wedge Dynamics in Philippine Subduction Zone]] · [[Home]] · [[A Code Listings]] →
