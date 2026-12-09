#!/usr/bin/env python3
"""Render a progressive report (tab-indented Markdown) as one self-contained HTML page.

The top level shows as the page. A group of lines with detail under it can be clicked:
detail 1 opens as a sheet laid over the page, and detail 2 as a small card by the group.
"Show all" lays every level out in place, indented, which is also how the page prints.

Usage:
    render_report.py REPORT.md [-o OUT.html] [--title TITLE] [--open]
    render_report.py - -o OUT.html < REPORT.md

Python 3 standard library only; the page needs no network.
"""

from __future__ import annotations

import argparse
import html
import re
import subprocess
import sys
import webbrowser
from datetime import date
from pathlib import Path

FENCE = re.compile(r"^\s*```")


# ---------------------------------------------------------------------------
# Levels


def split_level(body: str) -> tuple[list[str], dict[int, str]]:
    """Split a body into its own lines and the detail under each line.

    A line indented with a tab belongs to the nearest line above it at this level, one level
    deeper. The detail keeps its own deeper indents with one tab taken off. Lines inside a
    ``` fence are code, so their tabs are left alone.
    """
    lines: list[str] = []
    details: dict[int, list[str]] = {}
    blanks = 0
    in_fence = False
    detail_fence = False

    for raw in body.replace("\r\n", "\n").replace("\r", "\n").split("\n"):
        indented = raw.startswith("\t")
        owner = len(lines) - 1
        detail = details.get(owner)
        if not in_fence and (indented or (detail_fence and detail is not None)):
            if owner >= 0:
                into = detail if detail is not None else []
                if detail is not None:
                    into.extend([""] * blanks)
                blanks = 0
                line = raw[1:] if indented else raw
                into.append(line)
                if FENCE.match(line):
                    detail_fence = not detail_fence
                details[owner] = into
                continue
        if not raw.strip() and not in_fence:
            blanks += 1
            continue
        lines.extend([""] * blanks)
        blanks = 0
        detail_fence = False
        lines.append(raw if in_fence else raw.lstrip("\t"))
        if FENCE.match(raw):
            in_fence = not in_fence

    joined = {i: "\n".join(d).strip("\n") for i, d in details.items()}
    return lines, {i: d for i, d in joined.items() if d.strip()}


def groups_of(lines: list[str]) -> list[tuple[int, int]]:
    """Ranges of lines with no blank line between them (blank lines inside code don't count)."""
    ranges: list[tuple[int, int]] = []
    start = None
    in_fence = False
    for i, line in enumerate(lines):
        if not line.strip() and not in_fence:
            if start is not None:
                ranges.append((start, i))
                start = None
            continue
        if start is None:
            start = i
        if FENCE.match(line):
            in_fence = not in_fence
    if start is not None:
        ranges.append((start, len(lines)))
    return ranges


# ---------------------------------------------------------------------------
# Markdown (the small subset reports use)

INLINE = re.compile(
    r"(?P<code>`[^`]+`)"
    r"|\[(?P<ltext>[^\]]+)\]\((?P<href>https?://[^)\s]+)\)"
    r"|\*\*(?P<bold>.+?)\*\*"
    r"|~~(?P<strike>.+?)~~"
    r"|(?<![\w*])\*(?P<em>[^*\s](?:[^*]*[^*\s])?)\*(?![\w*])"
)


def inline(text: str) -> str:
    out: list[str] = []
    pos = 0
    for m in INLINE.finditer(text):
        out.append(html.escape(text[pos : m.start()]))
        if m.group("code"):
            out.append(f"<code>{html.escape(m.group('code')[1:-1])}</code>")
        elif m.group("href"):
            href = html.escape(m.group("href"), quote=True)
            out.append(f'<a href="{href}" target="_blank" rel="noopener">{inline(m.group("ltext"))}</a>')
        elif m.group("bold") is not None:
            out.append(f"<strong>{inline(m.group('bold'))}</strong>")
        elif m.group("strike") is not None:
            out.append(f"<del>{inline(m.group('strike'))}</del>")
        else:
            out.append(f"<em>{inline(m.group('em'))}</em>")
        pos = m.end()
    out.append(html.escape(text[pos:]))
    return "".join(out)


BULLET = re.compile(r"^(\s*)[-*] +(.*)$")
NUMBERED = re.compile(r"^(\s*)(\d+)[.)] +(.*)$")
HEADING = re.compile(r"^(#{1,6}) +(.*)$")
TABLE_RULE = re.compile(r"^\s*\|?\s*:?-{2,}:?\s*(\|\s*:?-{2,}:?\s*)*\|?\s*$")


def cells(row: str) -> list[str]:
    row = row.strip()
    if row.startswith("|"):
        row = row[1:]
    if row.endswith("|"):
        row = row[:-1]
    return [c.strip() for c in row.split("|")]


def markdown(text: str) -> str:
    """Render Markdown with every line of a paragraph kept on its own line."""
    # Tabs left at this point are stray (a level with no line above it), except inside code.
    lines: list[str] = []
    in_code = False
    for ln in text.split("\n"):
        if FENCE.match(ln):
            in_code = not in_code
            lines.append(ln.lstrip("\t"))
        else:
            lines.append(ln if in_code else ln.lstrip("\t"))
    out: list[str] = []
    para: list[str] = []
    i = 0

    def end_para() -> None:
        if para:
            out.append("<p>" + "".join(f'<span class="line">{inline(p)}</span>' for p in para) + "</p>")
            para.clear()

    while i < len(lines):
        line = lines[i]
        if FENCE.match(line):
            end_para()
            lang = line.strip()[3:].strip()
            code: list[str] = []
            i += 1
            while i < len(lines) and not FENCE.match(lines[i]):
                code.append(lines[i])
                i += 1
            i += 1
            label = f'<span class="lang">{html.escape(lang)}</span>' if lang else ""
            out.append(f"<pre>{label}<code>{html.escape(chr(10).join(code))}</code></pre>")
            continue
        if not line.strip():
            end_para()
            i += 1
            continue
        m = HEADING.match(line)
        if m:
            end_para()
            level = min(len(m.group(1)) + 1, 6)
            out.append(f"<h{level}>{inline(m.group(2))}</h{level}>")
            i += 1
            continue
        if line.lstrip().startswith("|") and i + 1 < len(lines) and TABLE_RULE.match(lines[i + 1]):
            end_para()
            head = cells(line)
            i += 2
            rows: list[list[str]] = []
            while i < len(lines) and lines[i].lstrip().startswith("|"):
                rows.append(cells(lines[i]))
                i += 1
            th = "".join(f"<th>{inline(c)}</th>" for c in head)
            body = "".join("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>" for r in rows)
            out.append(f'<div class="table"><table><thead><tr>{th}</tr></thead><tbody>{body}</tbody></table></div>')
            continue
        if line.startswith(">"):
            end_para()
            quoted: list[str] = []
            while i < len(lines) and lines[i].startswith(">"):
                quoted.append(lines[i][1:].lstrip())
                i += 1
            out.append(f"<blockquote>{markdown(chr(10).join(quoted))}</blockquote>")
            continue
        bullet, numbered = BULLET.match(line), NUMBERED.match(line)
        if bullet or numbered:
            end_para()
            tag = "ul" if bullet else "ol"
            pattern = BULLET if bullet else NUMBERED
            start = int(numbered.group(2)) if numbered else 1
            items: list[str] = []
            while i < len(lines):
                m = pattern.match(lines[i])
                if m:
                    items.append(inline(m.group(m.lastindex)))
                elif lines[i].strip() and items and lines[i].startswith((" ", "\t")):
                    items[-1] += " " + inline(lines[i].strip())
                else:
                    break
                i += 1
            start_attr = f' start="{start}"' if tag == "ol" and start != 1 else ""
            out.append(f"<{tag}{start_attr}>" + "".join(f"<li>{it}</li>" for it in items) + f"</{tag}>")
            continue
        para.append(line)
        i += 1
    end_para()
    return "\n".join(out)


def plain(text: str) -> str:
    """A one-line summary of a group, for the quote at the top of its detail sheet."""
    flat = re.sub(r"^\s*(?:[-*]|\d+[.)]|#+|>)\s+", "", text, flags=re.M)
    flat = re.sub(r"[`*~]|\[([^\]]+)\]\([^)]+\)", lambda m: m.group(1) or "", flat)
    flat = " ".join(flat.split())
    return flat if len(flat) <= 220 else flat[:217].rstrip() + "…"


# ---------------------------------------------------------------------------
# Levels to HTML


def render_level(body: str, depth: int) -> str:
    """Render one level. `depth` is the level its detail opens at (1 or 2), or 3 for none."""
    if depth > 2:
        return markdown(body)
    lines, details = split_level(body)
    parts: list[str] = []
    for start, end in groups_of(lines):
        text = "\n".join(lines[start:end])
        found = [details[i] for i in range(start, end) if i in details]
        inner = markdown(text)
        if not found:
            parts.append(f'<div class="group">{inner}</div>')
            continue
        detail = "\n\n".join(found)
        kind = "layer" if depth == 1 else "card"
        parts.append(
            f'<div class="group more" data-kind="{kind}" tabindex="0" role="button" '
            f'aria-expanded="false" data-about="{html.escape(plain(text), quote=True)}">'
            f'{inner}<div class="detail d{depth}">{render_level(detail, depth + 1)}</div></div>'
        )
    return "\n".join(parts)


CSS = r"""
:root{--paper:#fbfaf7;--ink:#1d1f23;--muted:#6b6f76;--rule:#e4e1da;--tint:#f1efe9;--accent:#2f6fde;--card:#fff;--code:#f3f1ec;--shadow:0 10px 40px rgba(20,20,30,.18)}
@media (prefers-color-scheme:dark){:root{--paper:#18191c;--ink:#e7e7ea;--muted:#9a9ca3;--rule:#2d2f34;--tint:#202227;--accent:#7aa7ff;--card:#23252a;--code:#26282d;--shadow:0 10px 40px rgba(0,0,0,.5)}}
*{box-sizing:border-box}
html{background:var(--paper);color:var(--ink);font:16px/1.55 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif}
body{margin:0}
main{max-width:46rem;margin:0 auto;padding:3rem 1.5rem 6rem}
header.top{display:flex;justify-content:space-between;align-items:baseline;gap:1rem;border-bottom:1px solid var(--rule);margin-bottom:1.5rem;padding-bottom:.75rem}
h1{font-size:1.6rem;line-height:1.25;margin:0}
.meta{color:var(--muted);font-size:.85rem;white-space:nowrap}
.hint{color:var(--muted);font-size:.85rem;margin:-.75rem 0 1.5rem}
button.toggle{font:inherit;font-size:.85rem;color:var(--accent);background:none;border:1px solid var(--rule);border-radius:6px;padding:.2rem .6rem;cursor:pointer}
.group{margin:0 0 1.1rem;border-radius:8px;padding:.15rem .6rem;margin-left:-.6rem;margin-right:-.6rem;position:relative}
.group>:first-child{margin-top:0}.group>:last-child{margin-bottom:0}
.more{cursor:pointer;border-left:3px solid var(--accent);border-top-left-radius:0;border-bottom-left-radius:0}
.more:hover,.more:focus-visible{background:var(--tint);outline:none}
.more.open{background:var(--tint)}
.more>.detail{display:none}
p{margin:.4rem 0}
p .line{display:block}
p .line+.line{margin-top:.3rem}
h2,h3,h4,h5,h6{line-height:1.3;margin:.6rem 0 .3rem}
h2{font-size:1.2rem}h3{font-size:1.05rem}
ul,ol{margin:.4rem 0;padding-left:1.4rem}
li+li{margin-top:.25rem}
a{color:var(--accent)}
code{font:.88em/1.4 ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;background:var(--code);padding:.1em .3em;border-radius:4px}
pre{background:var(--code);border-radius:8px;padding:.8rem 1rem;overflow:auto;position:relative;margin:.5rem 0}
pre code{background:none;padding:0;white-space:pre}
pre .lang{position:absolute;top:.3rem;right:.6rem;font-size:.7rem;color:var(--muted)}
blockquote{margin:.5rem 0;padding:.1rem 0 .1rem 1rem;border-left:3px solid var(--rule);color:var(--muted)}
.table{overflow:auto;margin:.5rem 0}
table{border-collapse:collapse;font-size:.92rem}
th,td{border:1px solid var(--rule);padding:.35rem .6rem;text-align:left;vertical-align:top}
th{background:var(--tint)}
.overlay{position:fixed;inset:0;background:rgba(10,12,16,.35);display:flex;justify-content:center;align-items:flex-start;overflow:auto;padding:3rem 1rem}
.sheet{background:var(--paper);max-width:44rem;width:100%;border-radius:12px;box-shadow:var(--shadow);padding:1.5rem 1.75rem 2rem}
.sheet-head{display:flex;justify-content:space-between;align-items:center;margin-bottom:.75rem}
.stamp{font-size:.75rem;letter-spacing:.08em;text-transform:uppercase;color:var(--muted)}
.close{font:inherit;font-size:.85rem;background:none;border:1px solid var(--rule);color:var(--ink);border-radius:6px;padding:.2rem .6rem;cursor:pointer}
.about{margin:0 0 1.25rem;font-style:italic}
.card{position:absolute;z-index:20;background:var(--card);border:1px solid var(--rule);border-radius:10px;box-shadow:var(--shadow);padding:.8rem 1rem 1rem;width:min(30rem,calc(100vw - 2rem));font-size:.92rem}
.card .sheet-head{margin-bottom:.4rem}
.scrim{position:fixed;inset:0;z-index:15}
body.all .hint{visibility:hidden}
body.all .more{cursor:default;background:none}
body.all .more>.detail{display:block;margin:.6rem 0 .2rem 1.2rem;padding-left:.9rem;border-left:2px dashed var(--rule)}
body.all .detail .more{border-left-color:var(--muted)}
@media print{button.toggle,.hint{display:none}.more{border-left:0}.more>.detail{display:block!important;margin:.4rem 0 .2rem 1.2rem;padding-left:.9rem;border-left:2px dashed var(--rule)}.overlay,.card,.scrim{display:none!important}}
"""

JS = r"""
(() => {
  const body = document.body;
  let layer = null, card = null, scrim = null;
  const detailOf = (g) => g.querySelector(':scope > .detail');

  function closeCard() {
    if (!card) return;
    card.remove(); scrim.remove(); card = scrim = null;
    document.querySelectorAll('.more.open[data-kind="card"]').forEach((g) => { g.classList.remove('open'); g.setAttribute('aria-expanded', 'false'); });
  }
  function closeLayer() {
    closeCard();
    if (!layer) return;
    layer.remove(); layer = null;
    document.querySelectorAll('.more.open').forEach((g) => { g.classList.remove('open'); g.setAttribute('aria-expanded', 'false'); });
    body.style.overflow = '';
  }
  function head(label, onClose) {
    const h = document.createElement('div'); h.className = 'sheet-head';
    const s = document.createElement('span'); s.className = 'stamp'; s.textContent = label;
    const b = document.createElement('button'); b.className = 'close'; b.type = 'button'; b.textContent = 'Back'; b.addEventListener('click', onClose);
    h.append(s, b); return h;
  }
  function openLayer(g) {
    closeLayer();
    layer = document.createElement('div'); layer.className = 'overlay';
    layer.addEventListener('click', (e) => { if (e.target === layer) closeLayer(); });
    const sheet = document.createElement('article'); sheet.className = 'sheet';
    const about = document.createElement('blockquote'); about.className = 'about'; about.textContent = g.dataset.about;
    const content = document.createElement('div'); content.innerHTML = detailOf(g).innerHTML;
    sheet.append(head('More detail', closeLayer), about, content);
    layer.append(sheet); body.append(layer); body.style.overflow = 'hidden';
    g.classList.add('open'); g.setAttribute('aria-expanded', 'true');
    wire(content);
    sheet.querySelector('.close').focus();
  }
  function openCard(g) {
    closeCard();
    scrim = document.createElement('div'); scrim.className = 'scrim'; scrim.addEventListener('click', closeCard);
    card = document.createElement('aside'); card.className = 'card';
    const content = document.createElement('div'); content.innerHTML = detailOf(g).innerHTML;
    const h = head('Fine print', closeCard); h.querySelector('.close').textContent = '×';
    card.append(h, content);
    const host = layer || body;
    host.append(scrim, card);
    const r = g.getBoundingClientRect(), hr = (layer ? layer : document.documentElement).getBoundingClientRect();
    const scrollTop = layer ? layer.scrollTop : window.scrollY;
    let left = Math.min(r.left, window.innerWidth - card.offsetWidth - 16);
    card.style.left = Math.max(16, left) - (layer ? hr.left : 0) + 'px';
    card.style.top = r.bottom + scrollTop - (layer ? hr.top : 0) + 6 + 'px';
    g.classList.add('open'); g.setAttribute('aria-expanded', 'true');
    card.querySelector('.close').focus();
  }
  function wire(root) {
    root.querySelectorAll('.more').forEach((g) => {
      const open = (e) => {
        if (body.classList.contains('all')) return;
        if (e && (e.target.closest('a') || !getSelection().isCollapsed)) return;
        if (e) e.stopPropagation();
        g.dataset.kind === 'layer' ? openLayer(g) : openCard(g);
      };
      g.addEventListener('click', open);
      g.addEventListener('keydown', (e) => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); open(); } });
    });
  }
  wire(document.querySelector('#report'));
  document.addEventListener('keydown', (e) => { if (e.key === 'Escape') { if (card) closeCard(); else closeLayer(); } });
  const toggle = document.querySelector('button.toggle');
  if (toggle) toggle.addEventListener('click', () => {
    closeLayer();
    const all = body.classList.toggle('all');
    toggle.textContent = all ? 'Show top level' : 'Show all';
  });
})();
"""


def page(body: str, title: str) -> str:
    content = render_level(body, 1)
    today = date.today()
    layered = 'class="group more"' in content
    toggle = '<button class="toggle" type="button">Show all</button>' if layered else ""
    hint = '<p class="hint">Click a marked group for more detail. Esc goes back.</p>' if layered else ""
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<style>{CSS}</style>
</head>
<body>
<main>
<header class="top"><h1>{html.escape(title)}</h1><span class="meta">{today:%B} {today.day}, {today:%Y} {toggle}</span></header>
{hint}
<div id="report">
{content}
</div>
</main>
<script>{JS}</script>
</body>
</html>
"""


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("report", help="the report's Markdown file, or - for stdin")
    parser.add_argument("-o", "--output", help="where to write the HTML (default: next to the report, .html)")
    parser.add_argument("--title", help="the page title (default: the report's first # heading, or its file name)")
    parser.add_argument("--open", action="store_true", help="open the page in the default browser")
    args = parser.parse_args()

    if args.report == "-":
        body = sys.stdin.read()
        if not args.output:
            parser.error("-o is required when reading stdin")
    else:
        body = Path(args.report).read_text(encoding="utf-8")

    title = args.title
    if not title:
        m = re.match(r"\A\s*# +(.+)\n", body)
        if m:
            title = m.group(1).strip()
            body = body[m.end():]
        else:
            title = Path(args.report).stem.replace("-", " ").replace("_", " ").capitalize() if args.report != "-" else "Report"

    out = Path(args.output) if args.output else Path(args.report).with_suffix(".html")
    out.write_text(page(body, title), encoding="utf-8")
    print(out.resolve())
    if args.open:
        if sys.platform == "darwin":
            subprocess.run(["open", str(out.resolve())], check=False)
        else:
            webbrowser.open(out.resolve().as_uri())
    return 0


if __name__ == "__main__":
    sys.exit(main())
