"""Turn the FreeFEM refinement results into LaTeX tables and pgfplots data.

Reads  results/partA_singular.csv and results/partB_ramp.csv
Writes results/table_singular.tex, table_away.tex, table_ramp.tex and
       results/plot_<case>.dat (one file per curve family).
Rates are log2(e_n / e_2n), i.e. the observed order when n doubles.
Python 3 standard library only:  python3 make_tables.py
"""
import csv
import math
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
RES = HERE / "results"
ANGLE = {0.785398: r"$\pi/4$", 1.5708: r"$\pi/2$", 2.35619: r"$3\pi/4$"}


def angle_label(a):
    for k, v in ANGLE.items():
        if abs(float(a) - k) < 1e-4:
            return v
    return a


def rate(prev, cur):
    return "--" if prev is None or cur <= 0 else f"{math.log2(prev / cur):.2f}"


def sci(x):
    m, e = f"{x:.2e}".split("e")
    return rf"${m}\times 10^{{{int(e)}}}$"


def read(name):
    with open(RES / name, newline="") as f:
        return list(csv.DictReader(f))


def groups(rows, keys):
    out = {}
    for r in rows:
        out.setdefault(tuple(r[k] for k in keys), []).append(r)
    return out


def table_singular():
    rows = read("partA_singular.csv")
    g = groups(rows, ["geometry", "alpha"])
    # (1) global L2 error with rates and relative error
    lines = [r"\begin{tabular}{llrrrrr}", r"\toprule",
             r"Domain & $\alpha$ & $n$ & DoF & $\|u-u_h\|_{L^2(\Omega)}$ & rate & relative \\",
             r"\midrule"]
    for (geo, a), rs in g.items():
        prev = None
        for i, r in enumerate(rs):
            v = float(r["L2"])
            lines.append(" & ".join([geo if i == 0 else "", angle_label(a) if i == 0 else "",
                                     r["n"], r["dof"], sci(v), rate(prev, v),
                                     f"{100*float(r['relL2']):.2f}\\%"]) + r" \\")
            prev = v
        lines.append(r"\midrule")
    lines[-1] = r"\bottomrule"
    lines.append(r"\end{tabular}")
    (RES / "table_singular.tex").write_text("\n".join(lines) + "\n")
    # (2) errors away from the apex on the finest mesh, with the last observed rate
    cols = [("L2_away", r"$\|u-u_h\|_{L^2(\Omega_\rho)}$"), ("H1semi_away", r"$|u-u_h|_{H^1(\Omega_\rho)}$"),
            ("p_L2_away", r"$\|p-p_h\|_{L^2(\Omega_\rho)}$")]
    lines = [r"\begin{tabular}{ll" + "rr" * len(cols) + "}", r"\toprule",
             r"Domain & $\alpha$ & " + " & ".join(f"{t} & rate" for _, t in cols) + r" \\", r"\midrule"]
    for (geo, a), rs in g.items():
        last, prev = rs[-1], rs[-2]
        cells = [geo, angle_label(a)]
        for c, _ in cols:
            cells += [sci(float(last[c])), rate(float(prev[c]), float(last[c]))]
        lines.append(" & ".join(cells) + r" \\")
    lines += [r"\bottomrule", r"\end{tabular}"]
    (RES / "table_away.tex").write_text("\n".join(lines) + "\n")
    for (geo, a), rs in g.items():
        tag = f"{geo}_{float(a):.4f}".replace(".", "p")
        with open(RES / f"plotA_{tag}.dat", "w") as f:
            f.write("n h L2 L2away H1away pAway\n")
            for r in rs:
                f.write(f"{r['n']} {r['h']} {r['L2']} {r['L2_away']} {r['H1semi_away']} {r['p_L2_away']}\n")


def table_ramp():
    rows = read("partB_ramp.csv")
    lines = [r"\begin{tabular}{lrrrrr}", r"\toprule",
             r"$\alpha$ & $n$ & $\|u_n-u_{2n}\|_{L^2}$ & rate & $|u_n-u_{2n}|_{H^1}$ & rate \\",
             r"\midrule"]
    for (a,), rs in groups(rows, ["alpha"]).items():
        pl = ph = None
        for i, r in enumerate(rs):
            l2, h1 = float(r["L2_diff"]), float(r["H1semi_diff"])
            lines.append(" & ".join([angle_label(a) if i == 0 else "", r["n"],
                                     sci(l2), rate(pl, l2), sci(h1), rate(ph, h1)]) + r" \\")
            pl, ph = l2, h1
        lines.append(r"\midrule")
        tag = f"{float(a):.4f}".replace(".", "p")
        with open(RES / f"plotB_{tag}.dat", "w") as f:
            f.write("n h L2diff H1diff\n")
            for r in rs:
                f.write(f"{r['n']} {r['h']} {r['L2_diff']} {r['H1semi_diff']}\n")
    lines[-1] = r"\bottomrule"
    lines.append(r"\end{tabular}")
    (RES / "table_ramp.tex").write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    table_singular()
    table_ramp()
    for p in sorted(RES.glob("*.tex")) + sorted(RES.glob("plot*.dat")):
        print("wrote", p.relative_to(HERE))
