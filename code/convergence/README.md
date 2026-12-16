# Mesh-refinement study for Batchelor's cornerflow

Checks how fast the Taylor–Hood (P2–P1) approximation of the cornerflow converges, and why.

| File | What it is |
| --- | --- |
| `cornerflow_convergence.edp` | FreeFEM++ script: all computations (about 35 s in a 2-CPU Docker VM) |
| `make_tables.py` | Turns the CSV results into LaTeX tables and plot data (Python 3, stdlib only) |
| `results/` | Raw results (`partA_singular.csv`, `partB_ramp.csv`, `partC_errormap_pi2_n16.dat`), generated tables and plot data |
| `figures/` | pgfplots sources (`fig_*.tex`) and standalone wrappers (`convergence.tex`, `errormap.tex`) that build the thesis figures |

The write-up is the subsection *Mesh Refinement and the Corner Singularity* in Chapter 5
(`Content/4modeling.tex`, label `sec:refinement`). Its tables are copied from `results/table_*.tex`;
its figures are `Figures/study-convergence.pdf` and `Figures/study-errormap.pdf`, with PNG copies for
the Obsidian vault.

## What is computed

- **Part A — the problem as posed.** Slab velocity U on θ = 0, rigid plate on θ = α, so the
  boundary velocity jumps at the apex. Wedges α = π/4, π/2, 3π/4 on the sector r < 1, plus the unit
  square for α = π/2; meshes n = 8 … 128. Errors against the closed-form Batchelor solution, over the
  whole domain and on r > 0.25.
- **Part B — smoothed corner.** The slab velocity rises from 0 to U over δ = 0.1 (C¹ ramp). No closed
  form, so the error is the difference between meshes n and 2n.
- **Part C — error map.** Element-wise velocity error for α = π/2 on the 16 × 16 unit square.

## Findings

- The exact velocity is bounded but not in H¹ (|∇u| = |f″+f|/r), and the pressure ~ 1/r is not in
  L². The global L² velocity error therefore converges at first order only: observed rate 1.00 for
  every angle on the finest meshes.
- Away from the apex the optimal rates hold: about 3 for the velocity in L², 2 in H¹, 2 for the
  pressure. The singularity is local.
- With the smoothed corner the global rates rise to about 2–3 (L²) and 1.2–2 (H¹).
- The pressure coefficient √(C²+D²) is 0.574, 1.269 and 4.927 for α = 3π/4, π/2, π/4 (≈ 3U/α² for
  small α): a narrow wedge has a much stronger pressure singularity.

## Notes on the error integrals

- Errors are integrated with the `qf9pT` rule, whose points are all inside the triangles. The exact
  velocity is undefined at the apex vertex (it jumps from U to 0), so a rule with points on the vertices,
  such as `qf7pT`, would compare the solution against an arbitrary value there.
- The pressure is defined only up to a constant. The means on r > 0.25 are removed with the same
  quadrature rule as the norm, so the constant cancels exactly.

## Reproduce

```bash
# FreeFEM 4.17 official arm64 image (from the FreeFEM GitHub release, loaded with `docker load`)
docker run --rm -v "$PWD":/work -w /work freefem/freefem:v4.17-docker \
    FreeFem++ cornerflow_convergence.edp -nw -v 0
python3 make_tables.py
cd figures && pdflatex convergence.tex && pdflatex errormap.tex
cp convergence.pdf ../../../Figures/study-convergence.pdf
cp errormap.pdf ../../../Figures/study-errormap.pdf
```

The PNG copies were made with `qlmanage -t -s 1800 -o <dir> convergence.pdf errormap.pdf`.
If the results change, update the tables in the chapter from `results/table_*.tex`.

With a native FreeFEM install, `FreeFem++ cornerflow_convergence.edp -nw` does the same.
