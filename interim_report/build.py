"""Build the interim report PDF from report.html.

    python3 interim_report/build.py

Embeds Calibri/Cambria (from the local Microsoft Word install) and Figure 1 as
data URIs, draws Figure 2 from defender/v0/summary.json, writes the built HTML
to a temporary folder (it contains the fonts, so it is not kept in the repo)
and prints it to AIF_Interim_Report_Group1.pdf with headless Chrome.
"""
import base64
import json
import pathlib
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[1]
SRC = ROOT / "interim_report" / "report.html"
OUT = ROOT / "AIF_Interim_Report_Group1.pdf"
SUMMARY = ROOT / "defender" / "v0" / "summary.json"
FIG1 = ROOT / "figures" / "figure1_architecture.png"
FONT_DIR = pathlib.Path("/Applications/Microsoft Word.app/Contents/Resources/DFonts")
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

FONTS = [  # family, file, weight, style
    ("Calibri", "Calibri.ttf", 400, "normal"),
    ("Calibri", "Calibrib.ttf", 700, "normal"),
    ("Calibri", "Calibrii.ttf", 400, "italic"),
    ("Calibri", "Calibriz.ttf", 700, "italic"),
    ("Cambria", "Cambria.ttc", 400, "normal"),
    ("Cambria", "Cambriab.ttf", 700, "normal"),
    ("Cambria", "Cambriai.ttf", 400, "italic"),
]

D_MEM, D_FULL = "#3f66a8", "#c0661a"   # validated categorical pair (dataviz validator: all checks pass)
INK, MUTED, GRID = "#1f2937", "#5b6472", "#e3e6eb"


def b64(path):
    return base64.b64encode(path.read_bytes()).decode()


def font_css():
    rules = []
    for fam, f, w, s in FONTS:
        p = FONT_DIR / f
        if not p.exists():
            sys.exit(f"missing font {p}")
        rules.append(
            f"@font-face{{font-family:'{fam}';src:url(data:font/{'collection' if f.endswith('.ttc') else 'ttf'};base64,{b64(p)}) format('{'collection' if f.endswith('.ttc') else 'truetype'}');"
            f"font-weight:{w};font-style:{s};}}"
        )
    return "<style>" + "".join(rules) + "</style>"


def frac(s):
    k, n = s.split(" ")[0].split("/")
    return int(k), int(n)


def bar(x0, x1, y, h, color, r=4):
    """Horizontal bar, square at the baseline, 4px rounded data end."""
    if x1 - x0 <= 0:
        return ""
    r = min(r, (x1 - x0), h / 2)
    return (f'<path d="M{x0:.1f},{y:.1f} H{x1 - r:.1f} A{r},{r} 0 0 1 {x1:.1f},{y + r:.1f} '
            f'V{y + h - r:.1f} A{r},{r} 0 0 1 {x1 - r:.1f},{y + h:.1f} H{x0:.1f} Z" fill="{color}"/>')


def figure2():
    s = json.loads(SUMMARY.read_text())
    mem, full = s["D-MEM"]["results"], s["D-FULL"]["results"]
    rows = []
    for fam in ["F1", "F2", "F3", "F4", "F6"]:
        rows.append((fam, frac(mem["recall_family_cp"][fam]), frac(full["recall_family_cp"][fam])))
    rows.append(("All families", (mem["tp"], mem["suspicious"]), (full["tp"], full["suspicious"])))

    W, left, right = 640, 132, 40
    plot_w = W - left - right
    top, band, bh, gap = 34, 40, 12, 2
    H = top + band * len(rows) + 26
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
           f'style="font-family:Calibri,sans-serif;max-width:100%">']
    # legend
    lx = left
    for name, col in [("D-MEM v0 (per-invoice features)", D_MEM), ("D-FULL v0 (per-invoice, history and graph)", D_FULL)]:
        out.append(f'<rect x="{lx}" y="8" width="12" height="12" rx="2" fill="{col}"/>')
        out.append(f'<text x="{lx + 18}" y="18" font-size="12" fill="{INK}">{name}</text>')
        lx += 18 + len(name) * 6.1 + 22
    # grid and axis
    for t in [0, 25, 50, 75, 100]:
        x = left + plot_w * t / 100
        out.append(f'<line x1="{x:.1f}" y1="{top - 4}" x2="{x:.1f}" y2="{top + band * len(rows)}" stroke="{GRID}" stroke-width="1"/>')
        out.append(f'<text x="{x:.1f}" y="{top + band * len(rows) + 16}" font-size="11" fill="{MUTED}" text-anchor="middle">{t}%</text>')
    # bars
    for i, (fam, (mk, mn), (fk, fn)) in enumerate(rows):
        y0 = top + i * band + (band - (2 * bh + gap)) / 2
        label = fam if fam == "All families" else fam
        weight = "700" if fam == "All families" else "400"
        out.append(f'<text x="{left - 10}" y="{y0 + bh + 1:.1f}" font-size="12" font-weight="{weight}" fill="{INK}" text-anchor="end">{label}</text>')
        out.append(f'<text x="{left - 10}" y="{y0 + bh + 13:.1f}" font-size="10.5" fill="{MUTED}" text-anchor="end">n = {mn}</text>')
        for j, (k, n, col) in enumerate([(mk, mn, D_MEM), (fk, fn, D_FULL)]):
            y = y0 + j * (bh + gap)
            v = k / n
            x1 = left + plot_w * v
            out.append(bar(left, x1, y, bh, col))
            out.append(f'<text x="{x1 + 5:.1f}" y="{y + bh - 2:.1f}" font-size="11" fill="{INK}">{round(100 * v)}%</text>')
    out.append(f'<line x1="{left}" y1="{top - 4}" x2="{left}" y2="{top + band * len(rows)}" stroke="#9aa3b0" stroke-width="1"/>')
    out.append("</svg>")
    return "\n".join(out)


def main():
    html = SRC.read_text(encoding="utf-8")
    html = html.replace("<!--FONTS-->", font_css())
    html = html.replace("<!--FIG2-->", figure2())
    html = html.replace('src="../figures/figure1_architecture.png"', f'src="data:image/png;base64,{b64(FIG1)}"')
    with tempfile.TemporaryDirectory() as tmp:
        built = pathlib.Path(tmp) / "report_built.html"
        built.write_text(html, encoding="utf-8")
        cmd = [CHROME, "--headless", "--disable-gpu", "--no-pdf-header-footer",
               "--run-all-compositor-stages-before-draw", "--virtual-time-budget=10000",
               f"--print-to-pdf={OUT}", built.as_uri()]
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=180)
        if r.returncode != 0 or not OUT.exists():
            sys.exit(f"Chrome failed:\n{r.stderr}")
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
