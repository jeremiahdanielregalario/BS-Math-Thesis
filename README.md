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
├── Figures/              # Figures (PNG/JPEG)
├── notes/                # Obsidian vault notes, generated from the LaTeX source
├── .obsidian/            # Shared Obsidian settings (graph colors, callout styles)
└── tools/tex2obsidian.py # Regenerates notes/ from the LaTeX source
```

## Obsidian vault

The repository doubles as an [Obsidian](https://obsidian.md) vault for reading and studying the thesis as linked notes. Open the repository folder as a vault (**Open folder as vault**), then start at `notes/Home.md`.

- **Chapters and sections:** one note per chapter and section, with math rendered and ← → links for reading in order.
- **Cross-references:** equation, figure, table, listing and theorem numbers are links to their targets, using the thesis numbering.
- **Theorems and lemmas** (`notes/Results/`): one note each, with its proof, embedded where it appears in the text.
- **Glossary** (`notes/Concepts/`): a note for each term the thesis defines, quoting the defining passage. Backlinks show where else it's used.
- **References** (`notes/References/`): a note for each cited work with its BibTeX entry. Citations in the text link to them.
- **Indexes:** Theorems and Results, Glossary, List of Figures, List of Listings, Bibliography.

TikZ diagrams are kept as `tikz` code blocks. Install the **TikZJax** community plugin to see them drawn.

The notes are generated, so edit the LaTeX and regenerate rather than editing `notes/` by hand (regenerating overwrites it):

```bash
python3 tools/tex2obsidian.py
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

## License

[![CC BY 4.0](https://img.shields.io/badge/License-CC%20BY%204.0-lightgrey.svg)](https://creativecommons.org/licenses/by/4.0/)

© 2026 Jeremiah Daniel A. Regalario. This work is licensed under the [Creative Commons Attribution 4.0 International License](https://creativecommons.org/licenses/by/4.0/) (see [`LICENSE`](LICENSE)). You may share and adapt it for any purpose, provided you give appropriate credit.

**Third-party material is excluded.** The following figures are reproduced or adapted from other works and remain under their original owners' copyright; they are not covered by this license:

- `Figures/subductionzone.png`: modified from van Keken & Wilson (2023)
- `Figures/lipschitz.png` and `Figures/transform.png`: from J.-L. Guermond, *MATH 661: Finite Element Approximation Theory* (Texas A&M University). The TikZ diagrams in Chapter 3 credited to the same source are adaptations and are also attributed to it.

Figures derived from the USGS Slab2 dataset use U.S. Government public-domain data.

### Citation

```bibtex
@thesis{Regalario2026,
  author = {Regalario, Jeremiah Daniel A.},
  title  = {Finite Element Approximation of Batchelor's Cornerflow Model for Mantle-Wedge Dynamics in Subduction Zones},
  type   = {B.S. Thesis},
  school = {Institute of Mathematics, University of the Philippines Diliman},
  year   = {2026},
  url    = {https://github.com/jeremiahdanielregalario/BS-Math-Thesis}
}
```

## Acknowledgments

Computations and renderings used the Institute of Mathematics' Computing Research Laboratory (CRL), UP Diliman.
