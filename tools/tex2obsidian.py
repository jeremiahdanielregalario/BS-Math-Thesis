#!/usr/bin/env python3
"""
tex2obsidian.py: build the Obsidian vault in notes/ from the thesis LaTeX source.

    python3 tools/tex2obsidian.py

Reads main.tex, Content/*.tex and bibliog.bib, and regenerates notes/ from scratch
(hand edits inside notes/ are overwritten). The vault root is the repository root,
so notes embed images straight from Figures/. Shared Obsidian settings in .obsidian/
are created only if missing.

What it produces:
  - one note per chapter and per section, with LaTeX math kept as Obsidian MathJax
  - one note per theorem/lemma (embedded where it appears, proof attached)
  - glossary notes for terms defined with \\emph{...}
  - one note per cited reference, from bibliog.bib
  - indexes: Home, Theorems and Results, Glossary, List of Figures, List of Listings,
    Bibliography
  - \\ref, \\eqref and \\cite become wikilinks that show the thesis numbering
"""
import copy
import json
import re
import shutil
import sys
import textwrap
import unicodedata
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "notes"

# --------------------------------------------------------------------------------------
# Glossary: concept note -> \emph{...} spellings that define or refer to it
# --------------------------------------------------------------------------------------
CONCEPTS = {
    "Closure": ["closure"],
    "Cuboid": ["cuboid", "open cuboid"],
    "Lebesgue outer measure": ["outer measure"],
    "Lebesgue measurable set": ["measurable"],
    "Lebesgue measure": ["lebesgue measure"],
    "Support of a function": ["support", "finite support"],
    "Lebesgue integral": ["lebesgue integral", "lebesgue-integrable"],
    "Almost everywhere": ["almost everywhere"],
    "Weak derivative": ["weak partial derivative"],
    "Gradient": ["gradient"],
    "Jacobian": ["jacobian"],
    "Divergence": ["divergence"],
    "Curl": ["curl"],
    "Laplace operator": ["laplace operator", "laplacian"],
    "Laplace equation": ["laplace equation", "harmonic"],
    "Biharmonic equation": ["biharmonic equation", "biharmonic"],
    "Dirichlet boundary condition": ["dirichlet", "essential"],
    "Neumann boundary condition": ["neumann", "natural"],
    "Boundary": ["boundary point", "boundary"],
    "Connected set": ["connected", "disconnected"],
    "Domain": ["domain"],
    "Lipschitz continuity": ["lipschitz continuous", "lipschitz constant"],
    "Lipschitz domain": ["lipschitz domain"],
    "Triangulation": ["triangulation", "mesh size"],
    "Finite element": ["finite elements"],
    "Polyhedron": ["polyhedron"],
    "Geometric mapping": ["geometric mapping"],
    "Finite element space": ["finite element space (fes)"],
    "Poisson equation": ["1d poisson equation"],
    "Trial function": ["trial function"],
    "Lagrange shape functions": ["lagrange shape functions"],
    "Isoviscous rheology": ["isoviscous rheology"],
    "Lifting technique": ["lifting technique"],
    "Galerkin method": ["galerkin fem"],
    "Taylor–Hood element": ["taylor-hood finite element pair*"],  # * = prefix match
    "Frontal matrix": ["frontal matrices"],
    "Threshold partial pivoting": ["threshold partial pivoting"],
    "Schur complement": ["schur complement matrix"],
}
CONCEPT_CHAPTERS = {"2", "3", "4", "5"}

BLOCK_MATH = {"equation", "equation*", "align", "align*", "eqnarray", "eqnarray*",
              "gather", "gather*", "multline", "multline*", "displaymath"}
THEOREMS = {"theorem": "Theorem", "lemma": "Lemma", "corollary": "Corollary",
            "proposition": "Proposition", "definition": "Definition"}
LISTS = {"itemize", "enumerate", "description"}
TRANSPARENT = {"center", "flushleft", "flushright", "quote", "quotation", "small",
               "footnotesize"}
RAW_ENVS = ("ff", "fff", "ffapp", "lstlisting", "verbatim")

FORMAT_CMDS = {"emph": "*", "textit": "*", "textsl": "*", "textbf": "**"}
PLAIN_CMDS = {"textsc", "mbox", "text", "textrm", "textnormal", "textsf", "hbox",
              "textup", "textmd"}
DROP0 = {"noindent", "centering", "raggedright", "raggedleft", "medskip", "bigskip",
         "smallskip", "newpage", "clearpage", "footnotesize", "small", "normalsize",
         "large", "Large", "LARGE", "sffamily", "hfill", "indent", "protect", "par",
         "appendix", "arraybackslash", "bfseries", "itshape", "vfill", "allowbreak",
         "relax", "rmfamily", "scriptsize", "tiny", "hline", "toprule", "midrule",
         "bottomrule", "fussy", "sloppy"}
DROP1 = {"vspace", "hspace", "captionsetup", "phantom", "pagestyle", "thispagestyle",
         "color", "cline"}
SYMBOLS = {"ldots": "…", "dots": "…", "LaTeX": "LaTeX", "TeX": "TeX", "quad": " ",
           "qquad": "  ", "textendash": "–", "textemdash": "—", "copyright": "©",
           "ss": "ß", "ae": "æ", "o": "ø", "textasciitilde": "~", "textbackslash": "\\",
           "today": "", "textdegree": "°", "i": "ı"}
ACCENTS = {"'": "\u0301", "`": "\u0300", "^": "\u0302", '"': "\u0308", "~": "\u0303",
           "=": "\u0304", ".": "\u0307", "c": "\u0327", "u": "\u0306", "v": "\u030c",
           "H": "\u030b", "k": "\u0328", "r": "\u030a"}
GREEK = {n: c for n, c in zip(
    "alpha beta gamma delta epsilon varepsilon zeta eta theta vartheta iota kappa lambda "
    "mu nu xi pi rho sigma tau upsilon phi varphi chi psi omega Gamma Delta Theta Lambda "
    "Xi Pi Sigma Phi Psi Omega".split(),
    "αβγδεεζηθθικλμνξπρστυφφχψωΓΔΘΛΞΠΣΦΨΩ")}
GREEK.update({"partial": "∂", "infty": "∞", "nabla": "∇", "times": "×", "cdot": "·",
              "leq": "≤", "geq": "≥", "le": "≤", "ge": "≥", "to": "→", "in": "∈",
              "subseteq": "⊆", "subset": "⊂", "neq": "≠", "approx": "≈", "pm": "±"})


# --------------------------------------------------------------------------------------
# Low-level LaTeX parsing helpers
# --------------------------------------------------------------------------------------
def match_brace(s, i, open_="{", close="}"):
    """s[i] == open_; return the index of its matching close."""
    depth, j, n = 0, i, len(s)
    while j < n:
        c = s[j]
        if c == "\\":
            j += 2
            continue
        if c == open_:
            depth += 1
        elif c == close:
            depth -= 1
            if depth == 0:
                return j
        j += 1
    raise ValueError(f"unbalanced {open_!r} near: {s[i:i + 80]!r}")


def skip_ws(s, i, newlines=True):
    chars = " \t\n" if newlines else " \t"
    while i < len(s) and s[i] in chars:
        i += 1
    return i


def read_group(s, i):
    """Read a {group} starting at i (after whitespace). Returns (content|None, next_i)."""
    j = skip_ws(s, i)
    if j < len(s) and s[j] == "{":
        k = match_brace(s, j)
        return s[j + 1:k], k + 1
    return None, i


def read_opt(s, i):
    """Read an [optional] argument starting at i (spaces allowed, no newline)."""
    j = skip_ws(s, i, newlines=False)
    if j < len(s) and s[j] == "[":
        depth, k = 0, j
        while k < len(s):
            c = s[k]
            if c == "\\":
                k += 2
                continue
            if c == "{":
                k = match_brace(s, k) + 1
                continue
            if c == "[":
                depth += 1
            elif c == "]":
                depth -= 1
                if depth == 0:
                    return s[j + 1:k], k + 1
            k += 1
    return None, i


def find_env_end(s, name, i):
    """i: index just after \\begin{name}. Returns (body_end, after_end)."""
    pat = re.compile(r"\\(begin|end)\{" + re.escape(name) + r"\}")
    depth = 1
    for m in pat.finditer(s, i):
        depth += 1 if m.group(1) == "begin" else -1
        if depth == 0:
            return m.start(), m.end()
    raise ValueError(f"no \\end{{{name}}} after: {s[i:i + 80]!r}")


def split_top(s, sep):
    """Split s at sep ('\\\\' or '&') outside braces and nested environments."""
    parts, depth, env, start, i, n = [], 0, 0, 0, 0, len(s)
    while i < n:
        if s.startswith("\\begin{", i):
            env += 1
            i += 7
            continue
        if s.startswith("\\end{", i):
            env -= 1
            i += 5
            continue
        if sep == "\\\\" and s.startswith("\\\\", i) and depth == 0 and env == 0:
            parts.append(s[start:i])
            j = i + 2
            opt, j2 = read_opt(s, j)  # \\[2pt]
            i = j2 if opt is not None else j
            start = i
            continue
        c = s[i]
        if c == "\\":
            i += 2
            continue
        if c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
        elif c == sep and depth == 0 and env == 0:
            parts.append(s[start:i])
            start = i + 1
        i += 1
    parts.append(s[start:])
    return parts


def strip_comments(s):
    out = []
    for line in s.split("\n"):
        m = re.search(r"(?<!\\)%", line)
        if m:
            line = line[:m.start()]
            if not line.strip():
                continue  # a fully commented line does not break a paragraph
        out.append(line)
    return "\n".join(out)


def replace_cmd(s, name, nargs, fn):
    """Replace \\name{a1}...{an} (optional [..] args skipped) with fn(args)."""
    pat = re.compile(r"\\" + name + r"(?![a-zA-Z])\*?")
    pos, out = 0, []
    while True:
        m = pat.search(s, pos)
        if not m:
            break
        j, args = m.end(), []
        _, j = read_opt(s, j)
        ok = True
        for _ in range(nargs):
            a, j2 = read_group(s, j)
            if a is None:
                ok = False
                break
            args.append(a)
            j = j2
        if not ok:
            out.append(s[pos:m.end()])
            pos = m.end()
            continue
        out.append(s[pos:m.start()] + fn(args))
        pos = j
    out.append(s[pos:])
    return "".join(out)


def apply_accent(mark, ch):
    return unicodedata.normalize("NFC", ch + ACCENTS[mark]) if ch else ""


def simplify_math(m):
    m = re.sub(r"\\(left|right|big|Big|bigg|Bigg)(?![a-zA-Z])", "", m)
    for name, ch in GREEK.items():
        m = re.sub(r"\\" + name + r"(?![a-zA-Z])", ch, m)
    m = re.sub(r"\\[a-zA-Z]+\*?", "", m)
    return re.sub(r"[\\{}^_$]", "", m)


def plain_text(tex):
    """LaTeX fragment -> plain text (for filenames, aliases and lists)."""
    s = tex or ""
    s = re.sub(r"(?<!\\)\$([^$]*)\$", lambda m: simplify_math(m.group(1)), s)
    for _ in range(4):
        s = re.sub(r"\\[a-zA-Z]+\*?\s*\{([^{}]*)\}", r"\1", s)
    s = re.sub(r"\\(['`^\"~=.])\{?([a-zA-Z])\}?", lambda m: apply_accent(m.group(1), m.group(2)), s)
    s = s.replace("\\&", "&").replace("\\%", "%").replace("\\_", "_")
    s = simplify_math(s).replace("~", " ").replace("---", "—").replace("--", "–")
    return re.sub(r"\s+", " ", s).strip()


def safe_filename(name):
    name = name.replace(":", " -").replace("/", "-")
    name = re.sub(r'[\\*?"<>|#^\[\]]', "", name)
    return re.sub(r"\s+", " ", name).strip().rstrip(".")


def block_id(label):
    return re.sub(r"[^A-Za-z0-9-]+", "-", label).strip("-").lower()


def frontmatter(d):
    lines = ["---"]
    for k, v in d.items():
        lines.append(f"{k}: {json.dumps(v, ensure_ascii=False)}")
    lines.append("---")
    return "\n".join(lines)


def callout(kind, title, body, fold=""):
    lines = [f"> [!{kind}]{fold} {title}".rstrip()]
    for line in body.strip("\n").split("\n"):
        lines.append(f"> {line}" if line.strip() else ">")
    return "\n".join(lines)


def extract_raw(s, store):
    """Pull verbatim-like environments (code listings) out before comment stripping."""
    pat = re.compile(r"\\begin\{(" + "|".join(RAW_ENVS) + r")\}")
    out, pos = [], 0
    while True:
        m = pat.search(s, pos)
        if not m:
            break
        line_start = s.rfind("\n", 0, m.start()) + 1
        if re.search(r"(?<!\\)%", s[line_start:m.start()]):  # commented out
            out.append(s[pos:m.end()])
            pos = m.end()
            continue
        env, j = m.group(1), m.end()
        opt = title = None
        if env in ("ff", "ffapp"):
            opt, j = read_opt(s, j)
            title, j = read_group(s, j)
        elif env == "lstlisting":
            opt, j = read_opt(s, j)
        end_tag = "\\end{%s}" % env
        end = s.find(end_tag, j)
        store.append(dict(env=env, opt=opt, title=title, body=s[j:end]))
        out.append(s[pos:m.start()] + f"\x00RAW{len(store) - 1}\x00")
        pos = end + len(end_tag)
    out.append(s[pos:])
    return "".join(out)


def preprocess(s):
    s = replace_cmd(s, "resizebox", 3, lambda a: a[2])
    s = replace_cmd(s, "texorpdfstring", 2, lambda a: a[0])
    s = replace_cmd(s, "setlength", 2, lambda a: "")  # layout only
    s = replace_cmd(s, "renewcommand", 2, lambda a: "")
    s = replace_cmd(s, "captionsetup", 1, lambda a: "")
    return s


# --------------------------------------------------------------------------------------
# BibTeX
# --------------------------------------------------------------------------------------
def parse_bib(text):
    entries = {}
    for m in re.finditer(r"@(\w+)\s*\{\s*([^,\s]+)\s*,", text):
        typ, key = m.group(1).lower(), m.group(2)
        if typ in ("comment", "string", "preamble"):
            continue
        start = text.index("{", m.start())
        end = match_brace(text, start)
        body, fields, i = text[m.end():end], {}, 0
        while True:
            fm = re.compile(r"\s*([A-Za-z_-]+)\s*=\s*").match(body, i)
            if not fm:
                break
            name, i = fm.group(1).lower(), fm.end()
            if body[i] == "{":
                k = match_brace(body, i)
                val, i = body[i + 1:k], k + 1
            elif body[i] == '"':
                k = i + 1
                while body[k] != '"':
                    k = match_brace(body, k) + 1 if body[k] == "{" else k + 1
                val, i = body[i + 1:k], k + 1
            else:
                k = body.find(",", i)
                k = len(body) if k < 0 else k
                val, i = body[i:k].strip(), k
            fields[name] = re.sub(r"\s+", " ", val).strip()
            i = skip_ws(body, i)
            if i < len(body) and body[i] == ",":
                i += 1
        entries[key] = dict(type=typ, key=key, fields=fields, raw=text[m.start():end + 1])
    return entries


# --------------------------------------------------------------------------------------
# Converter
# --------------------------------------------------------------------------------------
class Ctx:
    def __init__(self, note, chap, anchor):
        self.note, self.chap, self.anchor = note, chap, anchor
        self.footnotes, self.in_float, self.tikz_pre, self.last_thm = [], None, [], None
        self.sub_num = None

    def child(self, **kw):
        c = copy.copy(self)
        c.__dict__.update(kw)
        return c


class Converter:
    def __init__(self, labels, bib):
        self.labels, self.bib = labels, bib
        self.collect, self.missing, self.unknown = {}, set(), set()
        self.raw, self.cnt, self.chap = [], defaultdict(int), None
        self.thm_notes, self.results = {}, []
        self.figures, self.listings, self.cited = [], [], []
        self.used_images = set()
        self.concept_index = {}
        for concept, spellings in CONCEPTS.items():
            for sp in spellings:
                self.concept_index[sp] = concept

    # ---- numbering and labels ----
    def next(self, kind):
        self.cnt[kind] += 1
        return f"{self.chap}.{self.cnt[kind]}"

    def register(self, label, note, num, kind, bid=None, heading=None):
        if label in self.collect:
            print(f"warning: duplicate label {label}", file=sys.stderr)
        self.collect[label] = dict(note=note, num=num, kind=kind, bid=bid, heading=heading)

    def link(self, label, ctx, fmt="{}"):
        info = self.labels.get(label)
        if not info:  # undefined in the thesis too: LaTeX prints ?? here
            self.missing.add(label)
            return fmt.format("??")
        text = fmt.format(info["num"])
        if info.get("bid"):
            part = f"#^{info['bid']}"
        elif info.get("heading"):
            part = f"#{info['heading']}"
        else:
            part = ""
        if info["note"] == ctx.note and part:
            return f"[[{part}|{text}]]"
        return f"[[{info['note']}{part}|{text}]]"

    def cite(self, keys, opt):
        parts = []
        for key in [k.strip() for k in keys.split(",") if k.strip()]:
            entry = self.bib.get(key)
            if not entry:
                self.missing.add("cite:" + key)
                parts.append(f"[{key}?]")
                continue
            if key not in self.cited:
                self.cited.append(key)
            parts.append(f"[[{safe_filename(key)}|{self.cite_label(entry)}]]")
        text = "; ".join(parts)
        return f"({text}, {self.inline(opt, None)})" if opt else f"({text})"

    def bib_text(self, s):
        return self.inline(s or "", None).strip()

    def authors(self, entry):
        raw = entry["fields"].get("author") or entry["fields"].get("editor") or ""
        return [a.strip() for a in re.split(r"\s+and\s+", raw) if a.strip()]

    def last_name(self, author):
        a = author.strip()
        if a.startswith("{") and a.endswith("}"):
            return self.bib_text(a[1:-1])
        if "," in a:
            return self.bib_text(a.split(",")[0])
        return self.bib_text(a.split()[-1])

    def cite_label(self, entry):
        names = [self.last_name(a) for a in self.authors(entry)]
        year = entry["fields"].get("year", "n.d.")
        if not names:
            who = self.bib_text(entry["fields"].get("title", entry["key"]))[:30]
        elif len(names) == 1:
            who = names[0]
        elif len(names) == 2:
            who = f"{names[0]} & {names[1]}"
        else:
            who = f"{names[0]} et al."
        return f"{who}, {year}"

    # ---- block-level rendering ----
    def render(self, s, ctx):
        out, buf, i, n = [], 0, 0, len(s)

        def flush(upto):
            txt = s[buf:upto]
            if txt.strip():
                out.append(self.paragraphs(txt, ctx))

        while i < n:
            c = s[i]
            if c == "\x00":
                flush(i)
                k = s.index("\x00", i + 1)
                out.append(self.listing(int(s[i + 4:k]), ctx))
                i = buf = k + 1
                continue
            if c == "$":
                if s.startswith("$$", i):
                    k = s.find("$$", i + 2)
                    flush(i)
                    out.append(self.display_math("displaymath", s[i + 2:k], ctx))
                    i = buf = k + 2
                    continue
                i = self.inline_math_end(s, i) + 1
                continue
            if c == "\\":
                if s.startswith("\\[", i):
                    k = s.find("\\]", i + 2)
                    flush(i)
                    out.append(self.display_math("displaymath", s[i + 2:k], ctx))
                    i = buf = k + 2
                    continue
                if s.startswith("\\(", i):
                    i = s.find("\\)", i + 2) + 2
                    continue
                m = re.match(r"\\begin\{([^}]+)\}", s[i:i + 40])
                if m:
                    env = m.group(1)
                    body_start = i + m.end()
                    body_end, after = find_env_end(s, env, body_start)
                    flush(i)
                    out.append(self.environment(env, s[body_start:body_end], ctx, s, i, after))
                    i = buf = after
                    continue
                m = re.match(r"\\(subsection|subsubsection|paragraph)(\*?)(?![a-zA-Z])", s[i:i + 20])
                if m:
                    flush(i)
                    j = i + m.end()
                    _, j = read_opt(s, j)
                    title, j = read_group(s, j)
                    out.append(self.heading(m.group(1), title, ctx, bool(m.group(2))))
                    i = buf = j
                    continue
                i += 2
                continue
            i += 1
        flush(n)
        return "\n\n".join(x.strip("\n") for x in out if x and x.strip())

    def paragraphs(self, txt, ctx):
        paras = []
        for para in re.split(r"\n\s*\n", txt):
            joined = " ".join(line.strip() for line in para.split("\n"))
            md = self.inline(joined, ctx).strip()
            md = re.sub(r"[ \t]*\n[ \t]*", "\n", md)
            md = re.sub(r"\n{3,}", "\n\n", md)
            md = re.sub(r"  +", " ", md)
            if md:
                paras.append(md)
        return "\n\n".join(paras)

    def environment(self, env, body, ctx, s, start, after):
        if env in BLOCK_MATH:
            return self.display_math(env, body, ctx)
        if env in ("figure", "figure*", "table", "table*"):
            return self.float_(env, body, ctx)
        if env in THEOREMS:
            return self.theorem(env, body, ctx, s, after)
        if env == "proof":
            return self.proof(body, ctx, s, start)
        if env == "example":
            opt, j = read_opt(body, 0)
            title = "Example" + (f" ({self.inline(opt, ctx).strip()})" if opt else "")
            return callout("example", title, self.render(body[j:], ctx))
        if env in LISTS:
            return self.list_(env, body, ctx)
        if env == "tikzpicture":
            return self.tikz(body, ctx)
        if env in ("tabular", "tabular*", "tabularx"):
            return self.tabular(body, ctx)
        if env == "minipage":
            _, j = read_opt(body, 0)
            _, j = read_group(body, j)
            return self.render(body[j:], ctx)
        if env not in TRANSPARENT:
            self.unknown.add("env:" + env)
        return self.render(body, ctx)

    def heading(self, kind, title, ctx, starred):
        level = {"subsection": "##", "subsubsection": "###", "paragraph": "####"}[kind]
        title_md = self.inline(title, ctx).strip()
        if starred or kind == "paragraph":
            return f"{level} {title_md}"
        if kind == "subsection":
            self.cnt["subsubsection"] = 0
            num = f"{ctx.anchor[2].split('.')[0]}.{self.cnt['section']}.{self.next_raw('subsection')}"
        else:
            num = f"{ctx.sub_num}.{self.next_raw('subsubsection')}"
        ctx.sub_num = num
        heading = f"{num} {title_md}"
        ctx.anchor = (ctx.note, heading if "$" not in heading else None, num)
        return f"{level} {heading}"

    def next_raw(self, kind):
        self.cnt[kind] += 1
        return self.cnt[kind]

    def display_math(self, env, body, ctx):
        body = body.strip()
        base = env.rstrip("*")
        numbered = not env.endswith("*") and env != "displaymath"
        labels = re.findall(r"\\label\{([^}]*)\}", body)
        bid = block_id(labels[0]) if labels else None
        if base in ("equation", "displaymath"):
            inner = re.sub(r"\\label\{[^}]*\}", "", body)
            inner = re.sub(r"\\(nonumber|notag)(?![a-zA-Z])", "", inner)
            if numbered:
                num = self.next("equation")
                for lab in labels:
                    self.register(lab, ctx.note, num, "equation", bid=bid)
                inner = inner.rstrip() + f" \\tag{{{num}}}"
            math = self.math_fix(inner.strip(), ctx)
        else:
            rows = split_top(body, "\\\\")
            new_rows = []
            for row in rows:
                labs = re.findall(r"\\label\{([^}]*)\}", row)
                nonum = re.search(r"\\(nonumber|notag)(?![a-zA-Z])", row)
                row = re.sub(r"\\label\{[^}]*\}", "", row)
                row = re.sub(r"\\(nonumber|notag)(?![a-zA-Z])", "", row)
                if base == "eqnarray":
                    cells = split_top(row, "&")
                    if len(cells) == 3:
                        row = f"{cells[0]}&{cells[1]}{cells[2]}"
                if not row.strip():
                    continue
                if numbered and not nonum:
                    num = self.next("equation")
                    for lab in labs:
                        self.register(lab, ctx.note, num, "equation", bid=bid)
                    row = row.rstrip() + f" \\tag{{{num}}}"
                new_rows.append(row.strip())
            name = {"eqnarray": "align"}.get(base, base) + "*"
            math = self.math_fix(f"\\begin{{{name}}}\n" + " \\\\\n".join(new_rows) + f"\n\\end{{{name}}}", ctx)
        out = f"$$\n{math}\n$$"
        return out + (f"\n^{bid}" if bid else "")

    def math_fix(self, m, ctx):
        m = re.sub(r"\\supp(?![a-zA-Z])", r"\\operatorname{supp}", m)
        m = re.sub(r"\\label\{[^}]*\}", "", m)
        m = replace_cmd(m, "eqref", 1, lambda a: "\\text{(" + self.ref_num(a[0]) + ")}")
        m = replace_cmd(m, "ref", 1, lambda a: "\\text{" + self.ref_num(a[0]) + "}")

        def fix_text(args):
            inner = args[0]
            if "$" not in inner:
                return "\\text{" + inner + "}"
            parts = re.split(r"(?<!\\)\$", inner)
            return "".join((f"\\text{{{p}}}" if p else "") if k % 2 == 0 else p
                           for k, p in enumerate(parts))
        return replace_cmd(m, "text", 1, fix_text)

    def ref_num(self, label):
        info = self.labels.get(label)
        if not info:
            self.missing.add(label)
            return "??"
        return info["num"]

    def float_(self, env, body, ctx):
        kind = "Table" if env.startswith("table") else "Figure"
        _, j = read_opt(body, 0)
        body = body[j:]
        caps = [m.start() for m in re.finditer(r"\\caption(?![a-zA-Z])", body)]
        nums = [self.next(kind.lower()) for _ in caps]
        cap_label = {}
        for m in re.finditer(r"\\label\{([^}]*)\}", body):
            if not caps:
                break
            prev = [k for k, c in enumerate(caps) if c < m.start()]
            k = prev[-1] if prev else 0
            if k in cap_label:
                continue
            cap_label[k] = m.group(1)
            self.register(m.group(1), ctx.note, nums[k], kind.lower(), bid=block_id(m.group(1)))
        sub = ctx.child(in_float=dict(kind=kind, nums=nums, cap_label=cap_label, k=0), tikz_pre=[])
        return self.render(body, sub)

    def theorem(self, env, body, ctx, s, after):
        opt, j = read_opt(body, 0)
        content = body[j:]
        kind = THEOREMS[env]
        num = self.next("definition" if env == "definition" else "theorem")
        title_plain = plain_text(opt) if opt else ""
        name = safe_filename(f"{kind} {num}" + (f" ({title_plain})" if title_plain else ""))
        # labels at the top level of the theorem body name the theorem itself
        top = []
        depth = 0
        for m in re.finditer(r"\\(begin|end)\{[^}]*\}|\\label\{([^}]*)\}", content):
            if m.group(1) == "begin":
                depth += 1
            elif m.group(1) == "end":
                depth -= 1
            elif depth == 0:
                top.append(m)
        for m in reversed(top):
            self.register(m.group(2), name, num, env)
            content = content[:m.start()] + content[m.end():]
        sub = Ctx(name, ctx.chap, (name, None, num))
        md = self.render(content, sub)
        title_md = f"{kind} {num}" + (f" ({self.inline(opt, sub).strip()})" if opt else "")
        self.thm_notes[name] = dict(env=env, kind=kind, num=num, title_md=title_md, body=md,
                                    proofs=[], section=ctx.note, chap=ctx.chap,
                                    footnotes=sub.footnotes, title_plain=title_plain)
        self.results.append(name)
        ctx.last_thm = (id(s), after, name)
        return f"![[{name}]]"

    def proof(self, body, ctx, s, start):
        opt, j = read_opt(body, 0)
        title = self.inline(opt, ctx).strip() if opt else "Proof"
        last = ctx.last_thm
        if last and last[0] == id(s) and not s[last[1]:start].strip():
            note = self.thm_notes[last[2]]
            sub = Ctx(last[2], ctx.chap, (last[2], None, note["num"]))
            sub.footnotes = note["footnotes"]
            note["proofs"].append(callout("proof", title, self.render(body[j:], sub), "+"))
            return ""
        return callout("proof", title, self.render(body[j:], ctx), "+")

    def list_(self, env, body, ctx):
        items, depth, env_depth, cur = [], 0, 0, None
        i, n = 0, len(body)
        while i < n:
            if body.startswith("\\begin{", i):
                env_depth += 1
                i += 7
                continue
            if body.startswith("\\end{", i):
                env_depth -= 1
                i += 5
                continue
            m = re.match(r"\\item(?![a-zA-Z])", body[i:i + 6])
            if m and depth == 0 and env_depth == 0:
                if cur is not None:
                    items.append(body[cur:i])
                cur = i + m.end()
                i = cur
                continue
            c = body[i]
            if c == "\\":
                i += 2
                continue
            depth += c == "{"
            depth -= c == "}"
            i += 1
        if cur is not None:
            items.append(body[cur:])
        lines, k = [], 0
        for item in items:
            opt, j = read_opt(item, 0)
            md = self.render(item[j:], ctx).strip()
            k += 1
            marker = f"{k}." if env == "enumerate" and opt is None else "-"
            if opt is not None:
                lab = self.inline(opt, ctx).strip()
                md = (f"**{lab}** " if env == "description" else f"{lab} ") + md
            first, *rest = md.split("\n")
            lines.append(f"{marker} {first}".rstrip())
            pad = " " * (len(marker) + 1)
            lines.extend(pad + r if r.strip() else "" for r in rest)
        return "\n".join(lines)

    def tikz(self, body, ctx):
        code = textwrap.dedent("\\begin{tikzpicture}" + body + "\\end{tikzpicture}")
        lines = [line.rstrip() for line in code.split("\n") if line.strip()]
        pre = ctx.tikz_pre or []
        return ("```tikz\n\\usepackage{amsmath,amssymb}\n\\usetikzlibrary{calc}\n\\begin{document}\n"
                + "".join(p + "\n" for p in pre) + "\n".join(lines) + "\n\\end{document}\n```")

    def tabular(self, body, ctx):
        _, j = read_opt(body, 0)
        _, j = read_group(body, j)
        inner = body[j:]
        inner = re.sub(r"\\(hline|toprule|midrule|bottomrule|addlinespace)(?![a-zA-Z])", "", inner)
        inner = replace_cmd(inner, "cline", 1, lambda a: "")
        rows = [r for r in split_top(inner, "\\\\") if r.strip()]
        table = []
        for r in rows:
            cells = []
            for c in split_top(r, "&"):
                md = self.inline(" ".join(c.split()), ctx).strip().replace("\n", " ")
                md = re.sub(r"(?<!\\)\$(.+?)(?<!\\)\$",
                            lambda m: "$" + m.group(1).replace("\\|", "\\Vert ").replace("|", "\\vert ") + "$", md)
                cells.append(md)
            table.append(cells)
        if not table:
            return ""
        ncol = max(len(r) for r in table)
        table = [r + [""] * (ncol - len(r)) for r in table]
        lines = ["| " + " | ".join(table[0]) + " |", "|" + " --- |" * ncol]
        lines += ["| " + " | ".join(r) + " |" for r in table[1:]]
        return "\n".join(lines)

    def listing(self, idx, ctx):
        r = self.raw[idx]
        code = textwrap.dedent(r["body"].strip("\n")).rstrip()
        head = ""
        if r["env"] in ("ff", "ffapp"):
            num = self.next("listing")
            m = re.search(r"label\s*=\s*\{?([^},\]]+)", r["opt"] or "")
            lab = m.group(1).strip() if m else None
            bid = block_id(lab) if lab else f"listing-{num.replace('.', '-')}"
            if lab:
                self.register(lab, ctx.note, num, "listing", bid=bid)
            title = self.inline(r["title"] or "", ctx).strip()
            self.listings.append((num, plain_text(r["title"] or ""), ctx.note, bid))
            head = f"**Listing {num}:** {title} ^{bid}\n\n"
        return head + "```cpp\n" + code + "\n```"

    # ---- inline rendering ----
    def inline_math_end(self, s, i):
        """s[i] == '$' opens inline math; return index of the closing '$'."""
        depth, j = 0, i + 1
        while j < len(s):
            c = s[j]
            if c == "\\":
                j += 2
                continue
            if c == "{":
                depth += 1
            elif c == "}":
                depth -= 1
            elif c == "$" and depth <= 0:
                return j
            j += 1
        raise ValueError(f"unclosed $ near: {s[i:i + 80]!r}")

    def inline_math(self, m, ctx):
        m = self.math_fix(m, ctx).strip()
        return f"${m}$" if m else ""

    def inline(self, s, ctx):
        out, i, n = [], 0, len(s or "")
        s = s or ""
        while i < n:
            c = s[i]
            if c == "$":
                if s.startswith("$$", i):
                    k = s.find("$$", i + 2)
                    out.append("\n\n" + self.display_math("displaymath", s[i + 2:k], ctx) + "\n\n")
                    i = k + 2
                    continue
                k = self.inline_math_end(s, i)
                out.append(self.inline_math(s[i + 1:k], ctx))
                i = k + 1
                continue
            if c == "\\":
                if s.startswith("\\(", i):
                    k = s.find("\\)", i)
                    out.append(self.inline_math(s[i + 2:k], ctx))
                    i = k + 2
                    continue
                m = re.match(r"\\([a-zA-Z]+)\*?|\\(.)", s[i:i + 40])
                if m.group(1):
                    res, i = self.command(m.group(1), s, i + m.end(), ctx)
                    out.append(res)
                    continue
                ch = m.group(2)
                i += 2
                if ch in ACCENTS and ch not in "c":
                    arg, j = read_group(s, i)
                    if arg is not None:
                        out.append(apply_accent(ch, plain_text(arg)[:1]) + plain_text(arg)[1:])
                        i = j
                    elif i < n and s[i].isalpha():
                        out.append(apply_accent(ch, s[i]))
                        i += 1
                    continue
                out.append({"\\": "\n", ",": " ", ";": " ", ":": " ", " ": " ", "!": "",
                            "-": "", "/": "", "@": ""}.get(ch, ch))
                continue
            if c in "{}":
                i += 1
                continue
            if c == "~":
                out.append(" ")
                i += 1
                continue
            for tok, rep in (("``", "“"), ("''", "”"), ("---", "—"), ("--", "–")):
                if s.startswith(tok, i):
                    out.append(rep)
                    i += len(tok)
                    break
            else:
                out.append(c)
                i += 1
        return "".join(out)

    def concept_for(self, tex, ctx):
        if ctx is None or ctx.chap not in CONCEPT_CHAPTERS:
            return None
        plain = plain_text(tex).lower()
        if plain in self.concept_index:
            return self.concept_index[plain]
        for sp, concept in self.concept_index.items():
            if sp.endswith("*") and plain.startswith(sp[:-1]):
                return concept
        return None

    def command(self, name, s, j, ctx):
        """Handle \\name at s[j:] (just after the name). Returns (markdown, next_index)."""
        def wrap(mark, inner):
            if not inner.strip():
                return inner
            lead = inner[:len(inner) - len(inner.lstrip())]
            trail = inner[len(inner.rstrip()):]
            return f"{lead}{mark}{inner.strip()}{mark}{trail}"

        if name in FORMAT_CMDS:
            arg, j = read_group(s, j)
            arg = arg or ""
            rendered = self.inline(arg, ctx)
            if name == "emph" or name == "textit":
                concept = self.concept_for(arg, ctx)
                if concept:
                    text, math = rendered, ""
                    if "$" in rendered:
                        text, math = rendered.split("$", 1)
                        math = " $" + math
                    return wrap("*", f"[[{concept}|{text.strip()}]]{math}"), j
            return wrap(FORMAT_CMDS[name], rendered), j
        if name in PLAIN_CMDS:
            arg, j = read_group(s, j)
            return self.inline(arg or "", ctx), j
        if name == "texttt":
            arg, j = read_group(s, j)
            code = plain_text(arg or "")
            return (f"`{code}`" if code else ""), j
        if name == "underline":
            arg, j = read_group(s, j)
            return f"<u>{self.inline(arg or '', ctx)}</u>", j
        if name in ("textsuperscript", "textsubscript"):
            arg, j = read_group(s, j)
            tag = "sup" if name == "textsuperscript" else "sub"
            return f"<{tag}>{self.inline(arg or '', ctx)}</{tag}>", j
        if name == "footnote":
            arg, j = read_group(s, j)
            ctx.footnotes.append(self.inline(arg or "", ctx).strip())
            return f"[^{len(ctx.footnotes)}]", j
        if name == "url":
            arg, j = read_group(s, j)
            return f"<{arg}>", j
        if name == "href":
            url, j = read_group(s, j)
            text, j = read_group(s, j)
            return f"[{self.inline(text or '', ctx)}]({url})", j
        if name in ("ref", "autoref", "cref", "Cref"):
            arg, j = read_group(s, j)
            return self.link(arg, ctx), j
        if name == "eqref":
            arg, j = read_group(s, j)
            return self.link(arg, ctx, "({})"), j
        if name in ("cite", "citep", "citet", "parencite"):
            opt, j = read_opt(s, j)
            arg, j = read_group(s, j)
            return self.cite(arg or "", opt), j
        if name == "label":
            arg, j = read_group(s, j)
            if ctx is not None and not ctx.in_float:
                note, heading, num = ctx.anchor
                self.register(arg, note, num, "anchor", heading=heading)
            return "", j
        if name == "includegraphics":
            opt, j = read_opt(s, j)
            arg, j = read_group(s, j)
            return self.image(arg, opt), j
        if name == "caption":
            short, j = read_opt(s, j)
            arg, j = read_group(s, j)
            return self.caption(short, arg or "", ctx), j
        if name == "tikzset":
            arg, j = read_group(s, j)
            if ctx is not None:
                ctx.tikz_pre.append("\\tikzset{" + (arg or "") + "}")
            return "", j
        if name == "multicolumn":
            _, j = read_group(s, j)
            _, j = read_group(s, j)
            arg, j = read_group(s, j)
            return self.inline(arg or "", ctx), j
        if name == "textcolor":
            _, j = read_group(s, j)
            arg, j = read_group(s, j)
            return self.inline(arg or "", ctx), j
        if name in ACCENTS:  # \c{c}, \v{s}, ...
            arg, j = read_group(s, j)
            arg = plain_text(arg or "")
            return (apply_accent(name, arg[:1]) + arg[1:]) if arg else "", j
        if name in SYMBOLS:
            return SYMBOLS[name], j
        if name in DROP0:
            return "", skip_ws(s, j, newlines=False)
        if name in DROP1:
            _, j = read_opt(s, j)
            _, j = read_group(s, j)
            return "", j
        if name == "item":
            return "\n- ", j
        self.unknown.add(name)
        arg, j2 = read_group(s, j)
        if arg is not None:
            return self.inline(arg, ctx), j2
        return "", j

    def image(self, path, opt):
        p = path.strip()
        cand = [p] if Path(p).suffix else [p + e for e in (".png", ".jpg", ".jpeg", ".pdf")]
        found = next((c for c in cand if (ROOT / c).exists()), cand[0])
        if not (ROOT / found).exists():
            print(f"warning: image not found: {p}", file=sys.stderr)
        self.used_images.add(found)
        width = None
        if opt:
            m = re.search(r"width\s*=\s*([\d.]*)\s*\\(textwidth|linewidth|columnwidth)", opt)
            if m:
                width = int(float(m.group(1) or 1) * 700)
            else:
                m = re.search(r"width\s*=\s*([\d.]+)\s*(cm|in|mm|pt)", opt)
                if m:
                    width = int(float(m.group(1)) * {"cm": 38, "in": 96, "mm": 3.8, "pt": 1.33}[m.group(2)])
        return f"\n\n![[{found}|{width}]]\n\n" if width else f"\n\n![[{found}]]\n\n"

    def caption(self, short, long, ctx):
        fi = ctx.in_float if ctx is not None else None
        if not fi:
            return self.inline(long, ctx)
        k = fi["k"]
        fi["k"] += 1
        num, lab = fi["nums"][k], fi["cap_label"].get(k)
        bid = block_id(lab) if lab else f"{fi['kind'].lower()}-{num.replace('.', '-')}"
        text = self.inline(long, ctx).strip()
        self.figures.append((fi["kind"], num, plain_text(short or long), ctx.note, bid))
        return f"\n\n**{fi['kind']} {num}:** {text} ^{bid}\n\n"

    # ---- chapters ----
    def chapter(self, path, number):
        self.chap = number
        self.cnt = defaultdict(int)
        src = path.read_text(encoding="utf-8")
        src = preprocess(strip_comments(extract_raw(src, self.raw)))
        m = re.search(r"\\chapter(\*?)(?![a-zA-Z])", src)
        j = m.end()
        _, j = read_opt(src, j)
        title, j = read_group(src, j)
        rest = src[j:]
        title_plain = plain_text(title)
        chap_note = safe_filename(f"{number} {title_plain}")
        heads = [mm for mm in re.finditer(r"\\section(\*?)(?![a-zA-Z])", rest)]
        intro = rest[:heads[0].start()] if heads else rest
        ctx = Ctx(chap_note, number, (chap_note, None, number))
        chapter = dict(number=number, title_md=self.inline(title, None).strip(),
                       title_plain=title_plain, note=chap_note, sections=[])
        chapter["intro"] = self.render(intro, ctx)
        chapter["footnotes"] = ctx.footnotes
        for k, h in enumerate(heads):
            j = h.end()
            _, j = read_opt(rest, j)
            stitle, j = read_group(rest, j)
            body = rest[j:heads[k + 1].start()] if k + 1 < len(heads) else rest[j:]
            self.cnt["section"] += 1
            self.cnt["subsection"] = 0
            snum = f"{number}.{self.cnt['section']}"
            splain = plain_text(stitle)
            snote = safe_filename(f"{snum} {splain}")
            sctx = Ctx(snote, number, (snote, None, snum))
            md = self.render(body, sctx)
            chapter["sections"].append(dict(num=snum, note=snote, title_md=self.inline(stitle, None).strip(),
                                            title_plain=splain, body=md, footnotes=sctx.footnotes))
        return chapter


# --------------------------------------------------------------------------------------
# Vault assembly
# --------------------------------------------------------------------------------------
def thesis_meta():
    src = preprocess(strip_comments((ROOT / "main.tex").read_text(encoding="utf-8")))
    meta = {}
    for key in ("title", "authorfirst", "authorlast", "adviser", "degadvise", "examiner",
                "degexam", "chairman", "degchair", "submitdate", "abs"):
        m = re.search(r"\\" + key + r"\s*\{", src)
        if m:
            val, _ = read_group(src, m.end() - 1)
            meta[key] = val.strip()
    includes, appendix = [], False
    for m in re.finditer(r"\\appendix(?![a-zA-Z])|\\include\{([^}]+)\}", src):
        if m.group(0).startswith("\\appendix"):
            appendix = True
        else:
            includes.append((m.group(1), appendix))
    return meta, includes


def footnote_block(notes):
    return "\n\n" + "\n".join(f"[^{k}]: {t}" for k, t in enumerate(notes, 1)) if notes else ""


def build(conv, meta, includes):
    chapters, n_main, n_app = [], 0, 0
    for inc, is_app in includes:
        if is_app:
            number = chr(ord("A") + n_app)
            n_app += 1
        else:
            n_main += 1
            number = str(n_main)
        chapters.append(conv.chapter(ROOT / (inc + ".tex"), number))
    return chapters


def assemble(conv, meta, chapters):
    files = {}
    order = []
    for ch in chapters:
        order.append(ch["note"])
        order.extend(s["note"] for s in ch["sections"])
    chap_of = {}
    for ch in chapters:
        chap_of[ch["note"]] = ch
        for s in ch["sections"]:
            chap_of[s["note"]] = ch

    def folder(ch):
        return ch["note"]

    def nav(note):
        k = order.index(note)
        prev_ = f"← [[{order[k - 1]}]]" if k > 0 else ""
        next_ = f"[[{order[k + 1]}]] →" if k + 1 < len(order) else ""
        up = chap_of[note]["note"]
        mid = "[[Home]]" if up == note else f"[[{up}]] · [[Home]]"
        return "\n\n---\n" + " · ".join(x for x in (prev_, mid, next_) if x)

    # chapters and sections
    for ch in chapters:
        label = "Appendix" if ch["number"].isalpha() else "Chapter"
        parts = [frontmatter({"tags": ["thesis/chapter"], "chapter": ch["number"],
                              "aliases": [f"{label} {ch['number']}"]}),
                 f"# {label} {ch['number']}: {ch['title_md']}"]
        if ch["intro"]:
            parts.append(ch["intro"])
        if ch["sections"]:
            parts.append("## Sections\n" + "\n".join(f"- [[{s['note']}]]" for s in ch["sections"]))
        files[f"{folder(ch)}/{ch['note']}.md"] = "\n\n".join(parts) + footnote_block(ch["footnotes"]) + nav(ch["note"]) + "\n"
        for s in ch["sections"]:
            body = [frontmatter({"tags": ["thesis/section"], "section": s["num"],
                                 "chapter": f"[[{ch['note']}]]", "aliases": [f"Section {s['num']}"]}),
                    f"# {s['num']} {s['title_md']}", s["body"]]
            files[f"{folder(ch)}/{s['note']}.md"] = "\n\n".join(body) + footnote_block(s["footnotes"]) + nav(s["note"]) + "\n"

    # theorem notes
    for name, t in conv.thm_notes.items():
        ch = next(c for c in chapters if c["number"] == t["chap"])
        parts = [frontmatter({"tags": [f"thesis/{t['env']}"], "number": t["num"],
                              "chapter": f"[[{ch['note']}]]", "section": f"[[{t['section']}]]",
                              "aliases": [f"{t['kind']} {t['num']}"] + ([t["title_plain"]] if t["title_plain"] else [])}),
                 callout(t["env"], t["title_md"], t["body"])] + t["proofs"]
        files[f"Results/{name}.md"] = "\n\n".join(parts) + footnote_block(t["footnotes"]) + "\n"

    # glossary: first paragraph in reading order that links each concept
    concept_defs = {}
    link_re = re.compile(r"\[\[([^\]|#]+)\|")
    for note in order:
        ch = chap_of[note]
        md = ch["intro"] if note == ch["note"] else next(s["body"] for s in ch["sections"] if s["note"] == note)
        for para in md.split("\n\n"):
            for m in link_re.finditer(para):
                c = m.group(1)
                if c in CONCEPTS and c not in concept_defs:
                    concept_defs[c] = (note, para)
    for concept, (note, para) in concept_defs.items():
        para = re.sub(r"\[\[" + re.escape(concept) + r"\|([^\]]+)\]\]", r"**\1**", para)
        para = para.replace("[[#", f"[[{note}#")  # same-note links now point back at the source
        para = re.sub(r"\s\^[a-z0-9-]+$", "", para)  # block ids belong to the source note
        aliases = sorted({sp.rstrip("*") for sp in CONCEPTS[concept]} - {concept.lower()})
        files[f"Concepts/{concept}.md"] = "\n\n".join([
            frontmatter({"tags": ["thesis/concept"], "defined-in": f"[[{note}]]", "aliases": aliases}),
            f"# {concept}",
            callout("quote", f"From [[{note}]]", para),
        ]) + "\n"
    by_chapter = defaultdict(list)
    for concept, (note, _) in concept_defs.items():
        by_chapter[chap_of[note]["note"]].append((concept, note))
    gl = [frontmatter({"tags": ["thesis/index"]}), "# Glossary",
          f"{len(concept_defs)} terms, each linked to the passage of the thesis that defines it."]
    for ch in chapters:
        if ch["note"] in by_chapter:
            gl.append(f"## [[{ch['note']}]]\n" + "\n".join(
                f"- [[{c}]] · defined in [[{n}]]" for c, n in sorted(by_chapter[ch["note"]])))
    files["Glossary.md"] = "\n\n".join(gl) + "\n"

    # references
    for key in conv.cited:
        e = conv.bib[key]
        f = e["fields"]
        title = conv.bib_text(f.get("title", key))
        authors = [conv.bib_text(a) for a in conv.authors(e)]
        venue = conv.bib_text(f.get("journal") or f.get("booktitle") or f.get("publisher")
                              or f.get("institution") or f.get("school") or f.get("howpublished") or "")
        bits = [venue]
        if f.get("volume"):
            bits.append(f.get("volume") + (f"({f['number']})" if f.get("number") else ""))
        if f.get("pages"):
            bits.append(conv.bib_text(f["pages"]))
        cite_line = f"{'; '.join(authors) or '—'} ({f.get('year', 'n.d.')}). *{title}*." + \
                    (f" {', '.join(b for b in bits if b)}." if any(bits) else "")
        links = []
        if f.get("doi"):
            links.append(f"[DOI](https://doi.org/{f['doi']})")
        if f.get("url"):
            links.append(f"[Link]({f['url']})")
        fm = {"tags": ["thesis/reference"], "title": title, "authors": authors,
              "year": f.get("year", ""), "type": e["type"], "aliases": [conv.cite_label(e)]}
        body = [frontmatter(fm), f"# {title}", cite_line]
        if links:
            body.append(" · ".join(links))
        body.append("```bibtex\n" + e["raw"].strip() + "\n```")
        files[f"References/{safe_filename(key)}.md"] = "\n\n".join(body) + "\n"
    bib = [frontmatter({"tags": ["thesis/index"]}), "# Bibliography",
           f"{len(conv.cited)} references cited in the thesis."]
    bib.append("\n".join(f"- [[{safe_filename(k)}|{conv.cite_label(conv.bib[k])}]]: {conv.bib_text(conv.bib[k]['fields'].get('title', ''))}"
                         for k in sorted(conv.cited, key=lambda k: conv.cite_label(conv.bib[k]).lower())))
    files["Bibliography.md"] = "\n\n".join(bib) + "\n"

    # results index
    res = [frontmatter({"tags": ["thesis/index"]}), "# Theorems and Results"]
    for ch in chapters:
        names = [n for n in conv.results if conv.thm_notes[n]["chap"] == ch["number"]]
        if names:
            res.append(f"## [[{ch['note']}]]\n" + "\n".join(
                f"- [[{n}]] · in [[{conv.thm_notes[n]['section']}]]" for n in names))
    files["Theorems and Results.md"] = "\n\n".join(res) + "\n"

    # figures and tables index
    def short(t):
        return (t[:140] + "…") if len(t) > 140 else t
    lof = [frontmatter({"tags": ["thesis/index"]}), "# List of Figures"]
    for kind in ("Figure", "Table"):
        rows = [f for f in conv.figures if f[0] == kind]
        if rows:
            if kind == "Table":
                lof.append("## Tables")
            lof.append(f"| {kind} | Caption |\n| --- | --- |\n" + "\n".join(
                f"| [[{note}#^{bid}\\|{kind} {num}]] | {short(cap).replace('|', '/')} |"
                for _, num, cap, note, bid in rows))
    unused = sorted(p.name for p in (ROOT / "Figures").iterdir()
                    if p.is_file() and f"Figures/{p.name}" not in conv.used_images and not p.name.startswith("."))
    if unused:
        lof.append("## Figure files not used in the thesis\n" + "\n".join(f"- [[Figures/{u}]]" for u in unused))
    files["List of Figures.md"] = "\n\n".join(lof) + "\n"

    lol = [frontmatter({"tags": ["thesis/index"]}), "# List of Listings",
           "FreeFEM++ code listings from the thesis.",
           "| Listing | Title |\n| --- | --- |\n" + "\n".join(
               f"| [[{note}#^{bid}\\|Listing {num}]] | {title} |" for num, title, note, bid in conv.listings)]
    files["List of Listings.md"] = "\n\n".join(lol) + "\n"

    # home
    abstract = conv.paragraphs(meta.get("abs", ""), Ctx("Home", None, ("Home", None, "")))
    author = f"{meta.get('authorfirst', '')} {meta.get('authorlast', '')}".strip()
    chap_lines = []
    for ch in chapters:
        label = "Appendix" if ch["number"].isalpha() else "Chapter"
        chap_lines.append(f"- [[{ch['note']}|{label} {ch['number']}: {ch['title_plain']}]]")
        chap_lines.extend(f"    - [[{s['note']}]]" for s in ch["sections"])
    n_fig = sum(1 for f in conv.figures if f[0] == "Figure")
    n_tab = sum(1 for f in conv.figures if f[0] == "Table")
    home = [
        frontmatter({"tags": ["thesis/index"], "aliases": ["Index"]}),
        f"# {conv.inline(meta.get('title', 'Thesis'), None).strip()}",
        f"**{author}** · B.S. Mathematics · Institute of Mathematics, University of the Philippines Diliman · "
        f"{conv.inline(meta.get('submitdate', ''), None).strip()}\n"
        f"Adviser: {conv.inline(meta.get('adviser', ''), None).strip()}, {meta.get('degadvise', '')} · "
        f"Examiner: {conv.inline(meta.get('examiner', ''), None).strip()}, {meta.get('degexam', '')}",
        callout("abstract", "Abstract", abstract),
        "## Chapters\n" + "\n".join(chap_lines),
        "## Indexes\n" + "\n".join([
            f"- [[Theorems and Results]]: {len(conv.results)} theorems and lemmas",
            f"- [[Glossary]]: {len(concept_defs)} defined terms",
            f"- [[List of Figures]]: {n_fig} figures, {n_tab} tables",
            f"- [[List of Listings]]: {len(conv.listings)} FreeFEM++ listings",
            f"- [[Bibliography]]: {len(conv.cited)} references",
        ]),
        "## Using this vault\n"
        "- Start here, or follow the ← → links at the bottom of each chapter and section to read in order.\n"
        "- Equation, figure, theorem and citation numbers are links: click one to jump to it, hover to preview.\n"
        "- Theorems and lemmas are their own notes in `notes/Results/`, embedded where they appear in the text.\n"
        "- Terms defined in the thesis have notes in `notes/Concepts/`; check their backlinks to see where else they're used.\n"
        "- TikZ diagrams are `tikz` code blocks: install the **TikZJax** community plugin to see them drawn.\n"
        "- These notes are generated from the LaTeX source by `tools/tex2obsidian.py`. Rerun it after editing the thesis; it overwrites `notes/`.",
    ]
    files["Home.md"] = "\n\n".join(home) + "\n"
    return files, concept_defs


OBSIDIAN_CONFIG = {
    "app.json": {
        "userIgnoreFilters": ["Thesis-docs/", "tools/"],
        "attachmentFolderPath": "Figures",
        "newFileLocation": "folder",
        "newFileFolderPath": "notes",
        "alwaysUpdateLinks": True,
        "showUnsupportedFiles": False,
    },
    "appearance.json": {"enabledCssSnippets": ["thesis"]},
    "graph.json": {
        "search": "path:notes",
        "showTags": False,
        "showAttachments": False,
        "hideUnresolved": True,
        "showOrphans": True,
        "colorGroups": [
            {"query": "path:notes/Results", "color": {"a": 1, "rgb": 4486852}},
            {"query": "path:notes/Concepts", "color": {"a": 1, "rgb": 3055683}},
            {"query": "path:notes/References", "color": {"a": 1, "rgb": 14251782}},
            {"query": "tag:#thesis/chapter", "color": {"a": 1, "rgb": 9323693}},
        ],
    },
}
CSS = """/* Callout styles for thesis results (enabled in Settings → Appearance → CSS snippets) */
.callout[data-callout="theorem"]     { --callout-color: 68, 120, 196;  --callout-icon: lucide-sigma; }
.callout[data-callout="lemma"]       { --callout-color: 110, 132, 200; --callout-icon: lucide-puzzle; }
.callout[data-callout="corollary"]   { --callout-color: 110, 132, 200; --callout-icon: lucide-git-branch; }
.callout[data-callout="proposition"] { --callout-color: 68, 120, 196;  --callout-icon: lucide-scale; }
.callout[data-callout="definition"]  { --callout-color: 46, 160, 67;   --callout-icon: lucide-book-open; }
.callout[data-callout="proof"]       { --callout-color: 130, 130, 130; --callout-icon: lucide-square-check; }
"""


def write_config():
    cfg = ROOT / ".obsidian"
    (cfg / "snippets").mkdir(parents=True, exist_ok=True)
    for name, data in OBSIDIAN_CONFIG.items():
        p = cfg / name
        if not p.exists():
            p.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    css = cfg / "snippets" / "thesis.css"
    if not css.exists():
        css.write_text(CSS, encoding="utf-8")


def main():
    bib = parse_bib((ROOT / "bibliog.bib").read_text(encoding="utf-8"))
    meta, includes = thesis_meta()
    first = Converter({}, bib)          # pass 1: number everything, collect labels
    build(first, meta, includes)
    conv = Converter(first.collect, bib)  # pass 2: render with resolved references
    chapters = build(conv, meta, includes)
    files, concepts = assemble(conv, meta, chapters)

    if OUT.exists():
        shutil.rmtree(OUT)
    for rel, content in files.items():
        p = OUT / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(content, encoding="utf-8")
    write_config()

    print(f"wrote {len(files)} notes to {OUT.relative_to(ROOT)}/: "
          f"{sum(len(c['sections']) for c in chapters)} sections, {len(conv.results)} results, "
          f"{len(concepts)} concepts, {len(conv.cited)} references, "
          f"{len(conv.figures)} figures/tables, {len(conv.listings)} listings")
    if conv.missing:
        print("unresolved:", ", ".join(sorted(conv.missing)), file=sys.stderr)
    if conv.unknown:
        print("unhandled LaTeX:", ", ".join(sorted(conv.unknown)), file=sys.stderr)
    unused_concepts = sorted(set(CONCEPTS) - set(concepts))
    if unused_concepts:
        print("glossary terms not found:", ", ".join(unused_concepts), file=sys.stderr)


if __name__ == "__main__":
    main()
