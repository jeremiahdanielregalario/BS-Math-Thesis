# Code

FreeFEM++ scripts for the thesis. Each one runs on its own: `FreeFem++ <script> -nw`.
With the official Docker image (FreeFEM 4.17):

```bash
docker run --rm -v "$PWD":/work -w /work freefem/freefem:v4.17-docker FreeFem++ batchelor2d.edp -nw -v 0
```

| Script | In the thesis | What it does |
| --- | --- | --- |
| `batchelor2d.edp` | Listing A.1, Table 5.2, Figures 5.3–5.4 | 2D cornerflow for α = π/4 (triangle), π/2 (unit square) and 3π/4 (trapezoid), n = 40; prints the L² errors and writes VTK files |
| `batchelor3d.edp` | Listing A.2, Figure 5.11 | 3D extrusion of the α = π/4 wedge; θ is measured from the slab, U = 1 |
| `convergence/` | Section 5.4.5 | Mesh-refinement study of the corner singularity (see its README) |

The appendix listings are copies of `batchelor2d.edp` and `batchelor3d.edp`. If you change a script,
update the listing, and Table 5.2 if the numbers change.
