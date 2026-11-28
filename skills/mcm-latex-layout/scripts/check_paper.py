#!/usr/bin/env python3
"""Pre-submission checker for MCM/ICM and APMCM LaTeX papers.

    python check_paper.py path/to/main.tex --profile apmcm [--compile] [--max-pages 25]

Checks (FAIL = must fix before submitting, WARN = look at it):
  build : LaTeX errors, undefined refs/citations, duplicate labels, overfull boxes > 3pt,
          missing files, float too large  (reads main.log; --compile runs latexmk -xelatex first)
  source: CJK characters / full-width punctuation outside comments (APMCM forbids any Chinese),
          placeholders (\\TBD, TODO, XXX, lipsum, ???), missing graphics, low-resolution rasters,
          figure/table labels never referenced, figures referenced out of order
  pdf   : page budget, summary fits on page 1, contents on page 2, '??' (broken refs),
          CJK glyphs, PDF metadata (author/creator must not identify the team), header text
Exit code 1 if any FAIL.
"""
import argparse
import os
import re
import subprocess
import sys

CJK = re.compile(r"[\u3000-\u303f\u4e00-\u9fff\uff00-\uffef]")
PLACEHOLDER = re.compile(r"\\TBD\b|\bTODO\b|\bXXX+\b|\\lipsum|\?\?\?|\[citation needed\]", re.I)

results = []


def report(level, area, msg):
    results.append((level, area, msg))


def strip_comments(line):
    return re.sub(r"(?<!\\)%.*$", "", line)


def collect_sources(main):
    """Follow \\input / \\include recursively; return {path: [lines]}."""
    seen, order = {}, []
    base = os.path.dirname(os.path.abspath(main))

    def visit(p):
        if not p.endswith(".tex"):
            p += ".tex"
        full = p if os.path.isabs(p) else os.path.join(base, p)
        if full in seen or not os.path.exists(full):
            return
        with open(full, encoding="utf-8", errors="replace") as f:
            seen[full] = f.read().splitlines()
        order.append(full)
        for ln in seen[full]:
            for m in re.finditer(r"\\(?:input|include)\{([^}]+)\}", strip_comments(ln)):
                visit(m.group(1))

    visit(os.path.abspath(main))
    return seen, order, base


def check_build(main, do_compile):
    stem = os.path.splitext(main)[0]
    if do_compile:
        cmd = ["latexmk", "-xelatex", "-interaction=nonstopmode", "-halt-on-error", os.path.basename(main)]
        r = subprocess.run(cmd, cwd=os.path.dirname(os.path.abspath(main)) or ".", capture_output=True, text=True)
        if r.returncode != 0:
            report("FAIL", "build", f"latexmk exited {r.returncode}; see {stem}.log")
    log = stem + ".log"
    if not os.path.exists(log):
        report("WARN", "build", "no .log found - compile first or pass --compile")
        return
    txt = open(log, encoding="utf-8", errors="replace").read()
    for m in re.finditer(r"^! (.+)$", txt, re.M):
        report("FAIL", "build", f"LaTeX error: {m.group(1)[:120]}")
    for kind, pat in [("reference", r"Reference `([^']+)' on page \d+ undefined"),
                      ("citation", r"Citation `([^']+)' on page \d+ undefined")]:
        names = sorted(set(re.findall(pat, txt)) - {"LastPage"})
        if names:
            report("FAIL", "build", f"undefined {kind}s (compile twice?): {', '.join(names[:12])}")
    dup = sorted(set(re.findall(r"Label `([^']+)' multiply defined", txt)))
    if dup:
        report("FAIL", "build", f"duplicate labels: {', '.join(dup)}")
    for m in re.finditer(r"Overfull \\hbox \(([\d.]+)pt too wide\)[^\n]*lines (\d+)--(\d+)", txt):
        if float(m.group(1)) > 3:
            # find the most recent file opened before this point
            pre = txt[:m.start()]
            files = re.findall(r"\(([^()\s]+\.tex)", pre)
            report("WARN", "build", f"overfull hbox {m.group(1)}pt in {files[-1] if files else '?'} lines {m.group(2)}-{m.group(3)}")
    for m in re.finditer(r"(?:File|Package \w+ Error: File) `([^']+)' not found", txt):
        report("FAIL", "build", f"missing file: {m.group(1)}")
    if "Float too large" in txt:
        report("WARN", "build", "float too large for page - reduce width/height")
    if re.search(r"Rerun to get|Label\(s\) may have changed", txt):
        report("WARN", "build", "LaTeX asks for another run (cross-references may be stale)")


def check_sources(main, profile):
    srcs, order, base = collect_sources(main)
    labels, refs = [], []
    for path in order:
        rel = os.path.relpath(path, base)
        for i, raw in enumerate(srcs[path], 1):
            ln = strip_comments(raw)
            if CJK.search(ln):
                lvl = "FAIL" if profile == "apmcm" else "WARN"
                report(lvl, "source", f"{rel}:{i} non-ASCII CJK/full-width char: {ln.strip()[:60]!r}")
            if PLACEHOLDER.search(ln):
                report("FAIL", "source", f"{rel}:{i} placeholder: {ln.strip()[:70]!r}")
            for m in re.finditer(r"\\label\{((?:fig|tab|eq|alg|sec):[^}]+)\}", ln):
                labels.append((m.group(1), rel, i))
            for m in re.finditer(r"\\(?:[cC]ref|ref|eqref|autoref|pageref)\{([^}]+)\}", ln):
                refs.extend(x.strip() for x in m.group(1).split(","))
            for m in re.finditer(r"\\includegraphics(?:\[[^\]]*\])?\{([^}]+)\}", ln):
                check_graphic(m.group(1), base, rel, i)
    refset = set(refs)
    for lab, rel, i in labels:
        parent = re.sub(r"_[a-z]$", "", lab)          # sub-figure label fig:x_a -> fig:x
        if lab.startswith(("fig:", "tab:")) and lab not in refset and parent not in refset:
            report("WARN", "source", f"{rel}:{i} {lab} is never referenced in the text (every figure/table needs a sentence that points to it)")
    figs_defined = [lab for lab, _, _ in labels if lab.startswith("fig:")]
    first_ref = []
    for r in refs:
        if r.startswith("fig:") and r not in first_ref:
            first_ref.append(r)
    seq = [f for f in first_ref if f in figs_defined]
    if seq and seq != [f for f in figs_defined if f in seq]:
        report("WARN", "source", "figures are first referenced in a different order than they are numbered")
    nfig = sum(len(re.findall(r"\\begin\{figure\*?\}", "\n".join(v))) for v in srcs.values())
    ntab = sum(len(re.findall(r"\\begin\{table\*?\}", "\n".join(v))) for v in srcs.values())
    report("INFO", "source", f"{len(order)} source files, {nfig} figure floats, {ntab} table floats "
                             f"(O-award range: 10-25 figures, 2-8 tables)")


def check_graphic(name, base, rel, line):
    cands = [name] if os.path.splitext(name)[1] else [name + e for e in (".pdf", ".png", ".jpg", ".jpeg", ".eps")]
    for d in ("", "figures", "figure", "fig", "img", "images"):
        for c in cands:
            p = os.path.join(base, d, c)
            if os.path.exists(p):
                if p.lower().endswith((".png", ".jpg", ".jpeg")):
                    try:
                        from PIL import Image
                        w, _ = Image.open(p).size
                        if w < 1500:
                            report("WARN", "source", f"{rel}:{line} raster {os.path.basename(p)} is only {w}px wide "
                                                     "(blurry at full width; export PDF or >=300 dpi)")
                    except Exception:
                        pass
                return
    report("FAIL", "source", f"{rel}:{line} graphic not found: {name}")


def check_pdf(main, profile, max_pages):
    pdf = os.path.splitext(main)[0] + ".pdf"
    if not os.path.exists(pdf):
        report("WARN", "pdf", "no PDF found")
        return
    try:
        import pdfplumber
    except ImportError:
        report("WARN", "pdf", "pdfplumber not installed - PDF checks skipped")
        return
    with pdfplumber.open(pdf) as doc:
        pages = [(pg.extract_text() or "") for pg in doc.pages]
        meta = doc.metadata or {}
    n = len(pages)
    norm = [re.sub(r"\s+", " ", p) for p in pages]
    squash = [re.sub(r"\s+", "", p) for p in pages]
    # page 2 must be the table of contents -> otherwise the summary overflowed
    if n > 1 and "Contents" not in squash[1][:200]:
        report("FAIL", "pdf", "page 2 does not start with 'Contents' - the summary sheet probably runs over one page")
    words = len(re.findall(r"[A-Za-z]{2,}", norm[0]))
    if words > 650:
        report("WARN", "pdf", f"summary page has ~{words} words (O-award summaries: 340-590, aim for 380-520)")
    # page budget
    def first_page(pattern, start=2):
        for i in range(start, n):
            if re.search(pattern, squash[i][:300]):
                return i
        return None
    ai = first_page(r"ReportonUseofAI")
    app = None
    for i in range(2, n):
        if re.search(r"Appendices|AppendixA\b|\nA\s+\S", pages[i]) and re.search(r"Appendi|SourceCode|Code", squash[i]):
            app = i + 1          # the page where the appendix starts still belongs to the body
            break
    if profile == "mcm":
        counted = ai if ai is not None else n
        lvl = "FAIL" if counted > max_pages else "INFO"
        report(lvl, "pdf", f"{counted} pages before the AI report (limit {max_pages}, summary included); total {n}")
    else:
        body_end = app if app is not None else n
        body = body_end - 2   # minus summary + contents
        lvl = "FAIL" if body > max_pages else "INFO"
        report(lvl, "pdf", f"main body = {body} pages (pages 3..{body_end}); limit {max_pages}; appendix unlimited; total {n}")
    for i, t in enumerate(norm, 1):
        if "??" in t:
            report("FAIL", "pdf", f"page {i}: '??' - unresolved reference")
        if CJK.search(t):
            report("FAIL" if profile == "apmcm" else "WARN", "pdf", f"page {i}: CJK/full-width glyph in PDF text")
    # header check
    hdr = squash[2][:120] if n > 2 else ""
    if not re.search(r"Team.*Page\d+of\d+", hdr):
        report("WARN", "pdf", f"page 3 header does not look like 'Team ... Page x of N': {hdr[:60]!r}")
    if profile == "mcm":
        m = re.search(r"(20\d\d)", squash[0][:200])
        report("INFO", "pdf", f"summary sheet year = {m.group(1) if m else '?'} (must equal the contest year)")
    for k in ("Author", "/Author", "Creator", "/Creator", "Subject", "/Subject"):
        v = meta.get(k)
        if v and str(v).strip() and "LaTeX" not in str(v) and "TeX" not in str(v):
            report("WARN", "pdf", f"PDF metadata {k.strip('/')}={str(v)[:40]!r} - remove anything identifying the team")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("main")
    ap.add_argument("--profile", choices=["mcm", "apmcm"], default="apmcm")
    ap.add_argument("--compile", action="store_true")
    ap.add_argument("--max-pages", type=int, default=25)
    a = ap.parse_args()
    check_build(a.main, a.compile)
    check_sources(a.main, a.profile)
    check_pdf(a.main, a.profile, a.max_pages)
    order = {"FAIL": 0, "WARN": 1, "INFO": 2}
    for lvl, area, msg in sorted(results, key=lambda r: order[r[0]]):
        print(f"[{lvl}] {area:6s} {msg}")
    nf = sum(r[0] == "FAIL" for r in results)
    nw = sum(r[0] == "WARN" for r in results)
    print(f"\n{nf} FAIL, {nw} WARN")
    sys.exit(1 if nf else 0)


if __name__ == "__main__":
    main()
