import html
import re
import shutil
import unicodedata
from pathlib import Path

RECIPES_DIR = Path("recipes")
OUT_DIR = Path("site")
SITE_TITLE = "ReceTeo"
FORM_URL = "https://tally.so/r/rDVvA5"

COOKLANG_RE = re.compile(
    r"@([^@#~{}\n]+?)\{([^}]*)\}"
    r"|@(\w+)"
    r"|#([^@#~{}\n]+?)\{([^}]*)\}"
    r"|#(\w+)"
    r"|~([^@#~{}\n]*?)\{([^}]*)\}"
)
SECTION_RE = re.compile(r"=+\s*(.+?)\s*=*")
URL_RE = re.compile(r"https?://[^\s<>\"']+")

CSS = """
:root {
  --bg: #faf8f5;
  --surface: #ffffff;
  --text: #1f1f1f;
  --muted: #66635e;
  --border: #e6e2da;
  --accent: #b84a27;
  --accent-soft: #f7e6df;
  --timer-bg: #fff3cd;
  --timer-text: #664d03;
  --shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
}
@media (prefers-color-scheme: dark) {
  :root {
    --bg: #161514;
    --surface: #211f1d;
    --text: #ece9e4;
    --muted: #a39e96;
    --border: #33302c;
    --accent: #e06d48;
    --accent-soft: #36221b;
    --timer-bg: #3b3010;
    --timer-text: #ffda6a;
    --shadow: 0 2px 10px rgba(0, 0, 0, 0.35);
  }
}
* { box-sizing: border-box; }
body {
  font-family: system-ui, -apple-system, sans-serif;
  background: var(--bg);
  color: var(--text);
  margin: 0;
  line-height: 1.65;
}
a { color: var(--accent); text-decoration: none; }
a:hover { text-decoration: underline; }
.wrap { max-width: 980px; margin: 0 auto; padding: 1.5rem 1.2rem 4rem; }

/* Header */
header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 1rem;
  flex-wrap: wrap;
  padding-bottom: 1.2rem;
  margin-bottom: 1.5rem;
  border-bottom: 1px solid var(--border);
}
.brand {
  font-family: Georgia, "Times New Roman", serif;
  font-size: 1.8rem;
  font-weight: 700;
  color: var(--text);
  margin: 0;
}
.brand:hover { text-decoration: none; }
.btn {
  display: inline-flex;
  align-items: center;
  gap: .4rem;
  background: var(--accent);
  color: #fff;
  padding: .55rem 1rem;
  border-radius: 8px;
  font-weight: 600;
  font-size: .92rem;
  border: none;
  cursor: pointer;
}
.btn:hover { opacity: .9; text-decoration: none; }
.btn-outline {
  background: var(--surface);
  color: var(--text);
  border: 1px solid var(--border);
}
.btn-outline.active {
  background: var(--accent-soft);
  color: var(--accent);
  border-color: var(--accent);
}

/* Index: search, author filter, tags, grid */
.controls { display: flex; flex-direction: column; gap: .9rem; margin-bottom: 1.8rem; }
.controls-row { display: flex; flex-wrap: wrap; gap: .75rem; }
input[type="search"],
select#authorFilter {
  padding: .75rem 1rem;
  font-size: 1rem;
  border: 1px solid var(--border);
  border-radius: 10px;
  background: var(--surface);
  color: var(--text);
}
input[type="search"] { flex: 1 1 260px; min-width: 0; }
select#authorFilter { flex: 0 1 220px; cursor: pointer; }
.tag-bar { display: flex; flex-wrap: wrap; gap: .45rem; }
.chip {
  background: var(--surface);
  color: var(--muted);
  border: 1px solid var(--border);
  padding: .3rem .75rem;
  border-radius: 999px;
  font-size: .85rem;
  cursor: pointer;
}
.chip.active {
  background: var(--accent);
  color: #fff;
  border-color: var(--accent);
}
.grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(260px, 1fr));
  gap: 1.2rem;
}
.card {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 12px;
  overflow: hidden;
  box-shadow: var(--shadow);
  display: flex;
  flex-direction: column;
  transition: transform .15s ease;
}
.card:hover { transform: translateY(-2px); text-decoration: none; }
.card-img {
  width: 100%;
  aspect-ratio: 16 / 10;
  object-fit: cover;
  background: var(--accent-soft);
  display: flex;
  align-items: center;
  justify-content: center;
  color: var(--accent);
  font-size: 2rem;
}
.card-body { padding: 1rem; display: flex; flex-direction: column; gap: .45rem; }
.card-title {
  font-family: Georgia, "Times New Roman", serif;
  font-size: 1.2rem;
  font-weight: 700;
  color: var(--text);
  margin: 0;
}
.meta { color: var(--muted); font-size: .88rem; }
.tags { display: flex; flex-wrap: wrap; gap: .35rem; margin-top: .2rem; }
.tag {
  background: var(--accent-soft);
  color: var(--accent);
  padding: .15rem .55rem;
  border-radius: 6px;
  font-size: .78rem;
  font-weight: 500;
}

/* Recipe page */
.back-link { margin: 0; }
.print-only { display: none; }
h1.recipe-title {
  font-family: Georgia, "Times New Roman", serif;
  font-size: 2.1rem;
  line-height: 1.2;
  margin: .5rem 0 .4rem;
}
.recipe-hero {
  width: 100%;
  max-height: 420px;
  object-fit: cover;
  border-radius: 12px;
  margin: 1.2rem 0;
}
.toolbar {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 1rem;
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 10px;
  padding: .75rem 1rem;
  margin: 1.2rem 0 1.8rem;
}
.scaler { display: inline-flex; align-items: center; gap: .6rem; }
.scaler button {
  width: 2rem;
  height: 2rem;
  border-radius: 6px;
  border: 1px solid var(--border);
  background: var(--bg);
  color: var(--text);
  font-size: 1.1rem;
  cursor: pointer;
}
.recipe-layout {
  display: grid;
  grid-template-columns: 1fr;
  gap: 2rem;
}
@media (min-width: 760px) {
  .recipe-layout { grid-template-columns: 290px 1fr; align-items: start; }
  .sidebar { position: sticky; top: 1.5rem; }
}
.main-col { display: flex; flex-direction: column; gap: 1.2rem; }
.panel {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 12px;
  padding: 1.2rem;
}
.panel h2 {
  font-family: Georgia, "Times New Roman", serif;
  font-size: 1.25rem;
  margin: 0 0 .8rem;
}
.step-section {
  font-family: Georgia, "Times New Roman", serif;
  font-size: 1.05rem;
  color: var(--accent);
  margin: 1.2rem 0 .5rem;
}
.panel h2 + .step-section { margin-top: .2rem; }
.ing-list { list-style: none; padding: 0; margin: 0; }
.ing-list li { padding: .35rem 0; border-bottom: 1px dashed var(--border); }
.ing-list li:last-child { border-bottom: none; }
.ing-list label { display: flex; align-items: baseline; gap: .6rem; cursor: pointer; }
.ing-list input:checked + span { text-decoration: line-through; color: var(--muted); }
.steps { padding-left: 1.4rem; margin: 0; }
.steps li { margin-bottom: 1.1rem; padding-left: .3rem; }
.notes-list { margin: 0; padding-left: 1.2rem; }
.notes-list li { margin-bottom: .5rem; }
.notes-list li:last-child { margin-bottom: 0; }
.notes-list a { overflow-wrap: anywhere; }
.ing { font-weight: 600; }
.tool { font-style: italic; color: var(--muted); }
.timer {
  background: var(--timer-bg);
  color: var(--timer-text);
  padding: .05rem .4rem;
  border-radius: 4px;
  font-weight: 600;
  white-space: nowrap;
}
.empty { text-align: center; color: var(--muted); padding: 2rem 0; display: none; }

@media print {
  :root {
    --bg: #ffffff;
    --surface: #ffffff;
    --text: #000000;
    --muted: #333333;
    --border: #cccccc;
    --accent: #000000;
    --accent-soft: #f2f2f2;
    --timer-bg: transparent;
    --timer-text: #000000;
    --shadow: none;
  }
  body {
    background: #ffffff !important;
    color: #000000 !important;
    font-size: 11pt;
    line-height: 1.5;
  }
  .wrap { max-width: none; padding: 0; }
  header,
  .back-link,
  .toolbar,
  #wakeBtn,
  .ing-list input[type="checkbox"],
  .controls {
    display: none !important;
  }
  .print-only { display: block; margin: .3rem 0 0; font-weight: 600; }
  .recipe-layout { display: block; }
  .sidebar { position: static !important; margin-bottom: 1rem; }
  .main-col { display: block; }
  .panel,
  .card {
    background: #ffffff !important;
    box-shadow: none !important;
    border: 1px solid #cccccc;
  }
  .panel { margin-bottom: 1rem; padding: .9rem 1rem; }
  .card,
  .recipe-hero,
  .notes-panel,
  .steps li,
  .notes-list li,
  .ing-list li {
    break-inside: avoid;
    page-break-inside: avoid;
  }
  h1, h2, h3 {
    break-after: avoid;
    page-break-after: avoid;
  }
  .ing-list input:checked + span {
    text-decoration: none;
    color: #000000;
  }
  .tag,
  .timer {
    border: 1px solid #cccccc;
    background: #ffffff;
    color: #000000;
  }
}
"""


def normalize_text(text):
    nfd = unicodedata.normalize("NFD", text.lower())
    return "".join(ch for ch in nfd if unicodedata.category(ch) != "Mn")


def slugify(name):
    s = normalize_text(name)
    s = re.sub(r"[^a-z0-9]+", "-", s).strip("-")
    return s or "receta"


def norm_key(text):
    return " ".join(text.lower().split())


def format_amount(val):
    return f"{round(val, 4):.4f}".rstrip("0").rstrip(".")


def aggregate_ingredients(ingredients):
    result = []
    numeric_index = {}
    for name, amt_val, amt_str, unit in ingredients:
        if amt_val is not None:
            key = (norm_key(name), norm_key(unit))
            if key in numeric_index:
                idx = numeric_index[key]
                new_val = round(result[idx][1] + amt_val, 6)
                result[idx][1] = new_val
                result[idx][2] = format_amount(new_val)
            else:
                numeric_index[key] = len(result)
                result.append([name, amt_val, amt_str, unit])
        else:
            result.append([name, None, amt_str, unit])
    return [tuple(item) for item in result]


def format_note_html(text):
    parts = []
    pos = 0
    for m in URL_RE.finditer(text):
        start, end = m.span()
        url = m.group(0)
        trailing = ""
        while url and url[-1] in ".,;:!?)":
            if url[-1] == ")" and url.count("(") >= url.count(")"):
                break
            trailing = url[-1] + trailing
            url = url[:-1]
        if start > pos:
            parts.append(html.escape(text[pos:start]))
        if url:
            esc_url = html.escape(url, quote=True)
            parts.append(f'<a href="{esc_url}" target="_blank" rel="noopener">{esc_url}</a>')
        if trailing:
            parts.append(html.escape(trailing))
        pos = end
    if pos < len(text):
        parts.append(html.escape(text[pos:]))
    return "".join(parts)


def format_meta_line(meta):
    author = meta["author"] or "Anónimo"
    line = f"Por {html.escape(author)}"
    if meta["time"]:
        line += f' · ⏱ {html.escape(meta["time"])}'
    return line


def _apply_meta(meta, k, v):
    k = k.strip().lower()
    v = v.strip()
    if len(v) >= 2 and v[0] == v[-1] and v[0] in ("'", '"'):
        v = v[1:-1].strip()
    if k == "tags":
        meta[k] = [t.strip().strip("'\"") for t in v.strip("[]").split(",") if t.strip().strip("'\"")]
    elif k == "servings":
        try:
            meta[k] = float(v)
        except ValueError:
            meta[k] = 1
    else:
        meta[k] = v


def parse_frontmatter(text):
    text = text.lstrip("\ufeff")
    meta = {"title": "", "author": "", "servings": 1, "tags": [], "time": ""}
    body = text

    if text.startswith("---"):
        parts = text.split("---", 2)
        if len(parts) == 3:
            for line in parts[1].strip().splitlines():
                if ":" in line:
                    k, v = line.split(":", 1)
                    _apply_meta(meta, k, v)
            body = parts[2].strip()

    remaining_lines = []
    for line in body.splitlines():
        stripped = line.strip()
        if stripped.startswith(">>") and ":" in stripped[2:]:
            k, v = stripped[2:].split(":", 1)
            _apply_meta(meta, k, v)
        else:
            remaining_lines.append(line)

    return meta, "\n".join(remaining_lines).strip()


def parse_amount(raw):
    raw = raw.strip()
    if "/" in raw:
        try:
            a, b = raw.split("/", 1)
            return float(a) / float(b)
        except ValueError:
            return None
    try:
        return float(raw)
    except ValueError:
        return None


def parse_cooklang(body):
    ingredients, cookware, steps, notes = [], [], [], []

    def emit_step(step_lines):
        if not step_lines:
            return
        raw_step = " ".join(step_lines)
        parts = []
        pos = 0

        for m in COOKLANG_RE.finditer(raw_step):
            if m.start() > pos:
                parts.append(html.escape(raw_step[pos:m.start()]))
            pos = m.end()

            if m.group(1) is not None or m.group(3) is not None:
                name = (m.group(1) if m.group(1) is not None else m.group(3)).strip()
                spec = (m.group(2) or "").strip() if m.group(1) is not None else ""
                amt_str, unit = (spec.split("%", 1) + [""])[:2] if spec else ("", "")
                amt_str, unit = amt_str.strip(), unit.strip()
                amt_val = parse_amount(amt_str)
                ingredients.append((name, amt_val, amt_str, unit))
                if amt_val is not None:
                    qty = f'<span class="amt" data-base="{amt_val}">{html.escape(amt_str)}</span> {html.escape(unit)}'.strip()
                    parts.append(f'<span class="ing">{html.escape(name)} ({qty})</span>')
                elif amt_str:
                    qty = f"{html.escape(amt_str)} {html.escape(unit)}".strip()
                    parts.append(f'<span class="ing">{html.escape(name)} ({qty})</span>')
                else:
                    parts.append(f'<span class="ing">{html.escape(name)}</span>')
            elif m.group(4) is not None or m.group(6) is not None:
                name = (m.group(4) if m.group(4) is not None else m.group(6)).strip()
                if name not in cookware:
                    cookware.append(name)
                parts.append(f'<span class="tool">{html.escape(name)}</span>')
            else:
                spec = m.group(8).replace("%", " ").strip()
                parts.append(f'<span class="timer">⏱ {html.escape(spec)}</span>')

        if pos < len(raw_step):
            parts.append(html.escape(raw_step[pos:]))

        steps.append(("step", "".join(parts)))

    for block in re.split(r"\n\s*\n", body):
        step_lines = []
        for l in block.splitlines():
            stripped = l.strip()
            if not stripped or stripped.startswith("--"):
                continue
            sec_match = SECTION_RE.fullmatch(stripped)
            if sec_match:
                emit_step(step_lines)
                step_lines = []
                steps.append(("section", sec_match.group(1).strip()))
                continue
            if stripped.startswith(">"):
                note_text = stripped[1:].strip()
                if note_text:
                    notes.append(note_text)
                continue
            step_lines.append(stripped)
        emit_step(step_lines)

    return ingredients, cookware, steps, notes


def render_steps(steps):
    chunks = []
    current_list = []

    def flush():
        if current_list:
            chunks.append(f'<ol class="steps">{"".join(f"<li>{s}</li>" for s in current_list)}</ol>')
            current_list.clear()

    for kind, content in steps:
        if kind == "section":
            flush()
            chunks.append(f'<h3 class="step-section">{html.escape(content)}</h3>')
        else:
            current_list.append(content)
    flush()
    return "".join(chunks)


def header_html():
    return (
        f'<header>'
        f'<a class="brand" href="index.html">{html.escape(SITE_TITLE)}</a>'
        f'<a class="btn" href="{html.escape(FORM_URL)}" target="_blank" rel="noopener">+ Enviar receta</a>'
        f'</header>'
    )


def render_recipe(meta, ingredients, cookware, steps, notes, img_name):
    base_s = meta["servings"]
    base_s_disp = int(base_s) if float(base_s).is_integer() else base_s
    tags_html = "".join(f'<span class="tag">{html.escape(t)}</span>' for t in meta["tags"])
    img_html = (
        f'<img class="recipe-hero" src="{html.escape(img_name)}" alt="{html.escape(meta["title"])}">'
        if img_name else ""
    )

    ing_items = []
    for name, val, raw, unit in aggregate_ingredients(ingredients):
        if val is not None:
            unit_part = f" {html.escape(unit)}" if unit else ""
            txt = f'<strong><span class="amt" data-base="{val}">{html.escape(raw)}</span>{unit_part}</strong> {html.escape(name)}'
        elif raw:
            unit_part = f" {html.escape(unit)}" if unit else ""
            txt = f'<strong>{html.escape(raw)}{unit_part}</strong> {html.escape(name)}'
        else:
            txt = html.escape(name)
        ing_items.append(f'<li><label><input type="checkbox"><span>{txt}</span></label></li>')

    tools_html = (
        f'<div class="panel" style="margin-top:1rem;"><h2>Utensilios</h2>'
        f'<p class="meta" style="margin:0;">{", ".join(html.escape(c) for c in cookware)}</p></div>'
        if cookware else ""
    )
    steps_html = render_steps(steps)
    notes_html = (
        f'<section class="panel notes-panel"><h2>Notas y trucos</h2>'
        f'<ul class="notes-list">{"".join(f"<li>{format_note_html(n)}</li>" for n in notes)}</ul></section>'
        if notes else ""
    )

    return f"""<!doctype html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(meta["title"])} — {html.escape(SITE_TITLE)}</title><style>{CSS}</style></head>
<body><div class="wrap">
{header_html()}
<p class="back-link"><a href="index.html">← Todas las recetas</a></p>
<h1 class="recipe-title">{html.escape(meta["title"])}</h1>
<div class="meta">{format_meta_line(meta)}</div>
<p class="print-only">Raciones: <span id="printServings">{base_s_disp}</span></p>
<div class="tags" style="margin-top:.5rem;">{tags_html}</div>
{img_html}
<div class="toolbar">
  <div class="scaler">
    <strong>Raciones:</strong>
    <button type="button" onclick="scale(-1)" aria-label="Menos raciones">−</button>
    <span id="servings">{base_s_disp}</span>
    <button type="button" onclick="scale(1)" aria-label="Más raciones">+</button>
  </div>
  <button type="button" id="wakeBtn" class="btn btn-outline" style="display:none;" onclick="toggleWake()">
    ☀️ Mantener pantalla encendida
  </button>
</div>
<div class="recipe-layout">
  <aside class="sidebar">
    <div class="panel">
      <h2>Ingredientes</h2>
      <ul class="ing-list">{''.join(ing_items)}</ul>
    </div>
    {tools_html}
  </aside>
  <main class="main-col">
    <section class="panel">
      <h2>Preparación</h2>
      {steps_html}
    </section>
    {notes_html}
  </main>
</div>
</div>
<script>
const base = {base_s};
let current = base;
function scale(delta) {{
  current = Math.max(1, current + delta);
  document.getElementById('servings').textContent = current;
  const ps = document.getElementById('printServings');
  if (ps) ps.textContent = current;
  document.querySelectorAll('.amt').forEach(el => {{
    const v = parseFloat(el.dataset.base) * (current / base);
    el.textContent = Number.isInteger(v) ? v : +v.toFixed(1);
  }});
}}

let wakeLock = null;
const wakeBtn = document.getElementById('wakeBtn');
if ('wakeLock' in navigator) wakeBtn.style.display = 'inline-flex';
async function toggleWake() {{
  if (wakeLock) {{
    await wakeLock.release();
    wakeLock = null;
    wakeBtn.classList.remove('active');
    wakeBtn.textContent = '☀️ Mantener pantalla encendida';
  }} else {{
    try {{
      wakeLock = await navigator.wakeLock.request('screen');
      wakeBtn.classList.add('active');
      wakeBtn.textContent = '☀️ Pantalla encendida';
      wakeLock.addEventListener('release', () => {{
        wakeLock = null;
        wakeBtn.classList.remove('active');
        wakeBtn.textContent = '☀️ Mantener pantalla encendida';
      }});
    }} catch (e) {{}}
  }}
}}
</script>
</body></html>"""


def main():
    if OUT_DIR.exists():
        shutil.rmtree(OUT_DIR)
    OUT_DIR.mkdir(parents=True)

    index_items = []
    all_tags = {}
    all_authors = {}
    used_slugs = set()

    for path in sorted(RECIPES_DIR.rglob("*.cook")):
        meta, body = parse_frontmatter(path.read_text(encoding="utf-8"))
        if not meta["title"]:
            meta["title"] = path.stem.replace("-", " ").capitalize()
        author_disp = meta["author"] or "Anónimo"
        all_authors.setdefault(normalize_text(author_disp), author_disp)

        ingredients, cookware, steps, notes = parse_cooklang(body)
        for t in meta["tags"]:
            all_tags.setdefault(normalize_text(t), t)

        base_slug = slugify(path.stem)
        slug = base_slug
        suffix = 2
        while slug in used_slugs:
            slug = f"{base_slug}-{suffix}"
            suffix += 1
        used_slugs.add(slug)

        img_name = ""
        for ext in (".jpg", ".jpeg", ".png", ".webp"):
            candidate = path.with_suffix(ext)
            if candidate.exists():
                img_name = f"{slug}{ext}"
                shutil.copy2(candidate, OUT_DIR / img_name)
                break

        (OUT_DIR / f"{slug}.html").write_text(
            render_recipe(meta, ingredients, cookware, steps, notes, img_name),
            encoding="utf-8",
        )
        index_items.append((slug, meta, img_name, [name for name, *_ in ingredients]))

    author_options = ['<option value="">Todos los autores</option>']
    for key, label in sorted(all_authors.items(), key=lambda kv: kv[0]):
        author_options.append(f'<option value="{html.escape(key)}">{html.escape(label)}</option>')

    tag_chips = ['<button type="button" class="chip active" data-tag="">Todas</button>']
    for key, label in sorted(all_tags.items(), key=lambda kv: kv[0]):
        tag_chips.append(
            f'<button type="button" class="chip" data-tag="{html.escape(key)}">{html.escape(label)}</button>'
        )

    cards = []
    for slug, meta, img_name, ing_names in index_items:
        author_disp = meta["author"] or "Anónimo"
        tags_norm = ",".join(normalize_text(t) for t in meta["tags"])
        tags_html = "".join(f'<span class="tag">{html.escape(t)}</span>' for t in meta["tags"])
        search_raw = f'{meta["title"]} {author_disp} {" ".join(meta["tags"])} {" ".join(ing_names)}'
        search_data = html.escape(normalize_text(search_raw))
        thumb = (
            f'<img class="card-img" src="{html.escape(img_name)}" alt="{html.escape(meta["title"])}" loading="lazy">'
            if img_name else '<div class="card-img">🍳</div>'
        )
        cards.append(
            f'<a class="card" href="{html.escape(slug)}.html" data-search="{search_data}" data-tags="{html.escape(tags_norm)}" data-author="{html.escape(normalize_text(author_disp))}">'
            f'{thumb}'
            f'<div class="card-body">'
            f'<h2 class="card-title">{html.escape(meta["title"])}</h2>'
            f'<div class="meta">{format_meta_line(meta)}</div>'
            f'<div class="tags">{tags_html}</div>'
            f'</div></a>'
        )

    index_html = f"""<!doctype html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(SITE_TITLE)}</title><style>{CSS}</style></head>
<body><div class="wrap">
{header_html()}
<div class="controls">
  <div class="controls-row">
    <input type="search" id="q" placeholder="Buscar por plato, autor o ingrediente..." oninput="applyFilters()">
    <select id="authorFilter" aria-label="Filtrar por autor" onchange="applyFilters()">{''.join(author_options)}</select>
  </div>
  <div class="tag-bar">{''.join(tag_chips)}</div>
</div>
<div class="grid" id="grid">{''.join(cards)}</div>
<p class="empty" id="empty">No hay recetas que coincidan con el filtro.</p>
</div>
<script>
let activeTag = '';
function norm(s) {{
  return s.toLowerCase().normalize('NFD').replace(/[\\u0300-\\u036f]/g, '');
}}
document.querySelectorAll('.chip').forEach(btn => {{
  btn.addEventListener('click', () => {{
    document.querySelectorAll('.chip').forEach(b => b.classList.remove('active'));
    btn.classList.add('active');
    activeTag = btn.dataset.tag;
    applyFilters();
  }});
}});
function applyFilters() {{
  const q = norm(document.getElementById('q').value.trim());
  const author = document.getElementById('authorFilter').value;
  let visible = 0;
  document.querySelectorAll('.card').forEach(c => {{
    const matchText = !q || c.dataset.search.includes(q);
    const tags = c.dataset.tags ? c.dataset.tags.split(',') : [];
    const matchTag = !activeTag || tags.includes(activeTag);
    const matchAuthor = !author || c.dataset.author === author;
    const show = matchText && matchTag && matchAuthor;
    c.style.display = show ? '' : 'none';
    if (show) visible++;
  }});
  document.getElementById('empty').style.display = visible ? 'none' : 'block';
}}
</script>
</body></html>"""

    (OUT_DIR / "index.html").write_text(index_html, encoding="utf-8")
    print(f"Generadas {len(index_items)} recetas en {OUT_DIR}/")


if __name__ == "__main__":
    main()
