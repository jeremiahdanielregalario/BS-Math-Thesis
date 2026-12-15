# Finite Element Approximation of Batchelor's Cornerflow Model for Mantle-Wedge Dynamics in Subduction Zones

Undergraduate thesis (B.S. Mathematics) — **Jeremiah Daniel A. Regalario**
Institute of Mathematics, University of the Philippines Diliman · Submitted 11 June 2026

| | |
|---|---|
| **Adviser** | Rhudaina Z. Mohammad, Ph.D. |
| **Examiner** | Gervy Marie M. Angeles, Dr.rer.nat. |
| **Institute Director** | Jose Ernie C. Lope, Ph.D. |

## Abstract

Mantle-wedge flow in subduction zones governs the kinematic structures of convergent plate boundaries. Because of the complex rheology of the Earth's mantle, modeling it means solving the Stokes equations for creeping, highly viscous, incompressible fluids. This thesis approximates mantle-wedge flow with the **Finite Element Method (FEM)**. Treating the descending slab's motion as a kinematic boundary constraint and assuming an isoviscous rheology without thermal buoyancy reduces the system to classic linear Stokes flow. Its exact analytical solution is **Batchelor's cornerflow model**.

The computed flow fields agree closely with Batchelor's analytical solution and stay numerically stable across acute, right and obtuse wedge geometries. Narrow wedges compress the return flow and produce strong dynamic pressure gradients near the trench, consistent with high-friction, shallow-dipping subduction. Wider wedges broaden the flow and relax the pressure gradients, resembling the circulation that drives back-arc spreading.

The verified solver is then extended to geologically realistic boundaries. It runs on 2D empirical cross-sections, then on a fully **three-dimensional volumetric model of the Philippine subduction zone** built from the **USGS Slab2** dataset. These runs resolve the flow perturbations and localized shear zones caused by the curvilinear geometry of the Philippine Sea Plate.

## Contents

| Chapter | File |
|---|---|
| 1. Introduction | [`Content/1introduction.tex`](Content/1introduction.tex) |
| 2. Preliminaries — Lebesgue integration, $L^p$ spaces, weak derivatives, Sobolev spaces, PDEs | [`Content/2preliminaries.tex`](Content/2preliminaries.tex) |
| 3. Finite Element Method — discretization, approximation, implementation, 2D Poisson problem | [`Content/3fem.tex`](Content/3fem.tex) |
| 4. Batchelor's Cornerflow Model — analytical solution and mixed weak form | [`Content/4batchelor.tex`](Content/4batchelor.tex) |
| 5. FEM Approximation and Results — varying wedge angles, Philippine subduction zone | [`Content/4modeling.tex`](Content/4modeling.tex) |
| 6. Conclusion and Recommendations | [`Content/5conclusion+recommendation.tex`](Content/5conclusion+recommendation.tex) |
| Appendix A. Code Listings (FreeFEM++) | [`Content/appendixA.tex`](Content/appendixA.tex) |
| Appendix B. Additional Figures | [`Content/appendixB.tex`](Content/appendixB.tex) |

## Repository layout

```
.
├── main.tex              # Entry point: preamble, front matter, chapter includes
├── bibliog.bib           # Bibliography (BibTeX, abbrv style)
├── UPMATHBS1ADV.STY      # UP Institute of Mathematics B.S. thesis style
├── old.sty               # Older version of the thesis style (not loaded)
├── updlogo.png           # UP Diliman logo for the title page
├── Content/              # Chapters and appendices
└── Figures/              # Figures (PNG/JPEG)
```

## Building the PDF

Requires a TeX distribution (TeX Live, MacTeX or TinyTeX) with `pdflatex`, `bibtex` and `latexmk`.

```bash
latexmk -pdf main.tex
```

Notes:

- **minted:** the preamble loads `minted`, but nothing in the thesis uses it (the code listings use `listings` + `tcolorbox`). Either install `minted` (it also needs Python's Pygments and `-shell-escape`) or comment out `\usepackage{minted}` in `main.tex`.
- **Case-sensitive systems (Linux, Overleaf):** `main.tex` loads `\usepackage{upmathBS1ADV}`, but the file is named `UPMATHBS1ADV.STY`. macOS and Windows resolve this, but on a case-sensitive file system rename the file to `upmathBS1ADV.sty`.
- Other packages used: `amsmath`, `amssymb`, `amsthm`, `graphicx`, `hyperref`, `geometry`, `tcolorbox`, `listings`, `xcolor`, `cancel`, `tikz`, `booktabs`, `array`, `caption`, `multicol`, `epsfig`.

To remove build files:

```bash
latexmk -C
```

## Tools and data

- **[FreeFEM++](https://freefem.org/)** — finite element solver used for all simulations (listings in Appendix A)
- **[USGS Slab2](https://www.sciencebase.gov/catalog/item/5aa1b00ee4b0b1c392e86467)** — subduction zone geometry used for the Philippine Sea Plate model

## Classification

Thesis classification **F**: this thesis is available to the public.

## Acknowledgments

Computations and renderings used the Institute of Mathematics' Computing Research Laboratory (CRL), UP Diliman.
