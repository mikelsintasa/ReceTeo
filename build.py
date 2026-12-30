import html
import re
import shutil
from pathlib import Path

RECIPES_DIR = Path("recipes")
OUT_DIR = Path("site")

CSS = """
body { font-family: system-ui, sans-serif; max-width: 720px; margin: 2rem auto; padding: 0 1rem; line-height: 1.6; color: #222; }
a { color: #0b57d0; text-decoration: none; }
a:hover { text-decoration: underline; }
input[type="search"] { width: 100%; padding: .6rem; font-size: 1rem; margin-bottom: 1.5rem; box-sizing: border-box; }
.card { border-bottom: 1px solid #eee; padding: .8rem 0; }
.meta { color: #666; font-size: .9rem; }
.tag { background: #f0f2f5; padding: .15rem .5rem; border-radius: 4px; font-size: .8rem; margin-right: .3rem; }
.scaler { display: inline-flex; align-items: center; gap: .5rem; margin: 1rem 0; }
.scaler button { width: 2rem; height: 2rem; font-size: 1.1rem; cursor: pointer; }
.ing { font-weight: 600; }
.tool { font-style: italic; }
.timer { background: #fff3cd; padding: 0 .3rem; border-radius: 3px; }
img.hero { max-width: 100%; border-radius: 8px; margin: 1rem 0; }
"""

def parse_frontmatter(text):
    meta = {"title": "", "author": "", "servings": 1, "tags": []}
    if text.startswith("---"):
        parts = text.split("---", 2)
        if len(parts) == 3:
            for line in parts[1].strip().splitlines():
                if ":" in line:
                    k, v = [x.strip() for x in line.split(":", 1)]
                    if k == "tags":
                        meta[k] = [t.strip() for t in v.strip("[]").split(",") if t.strip()]
                    elif k == "servings":
                        try:
                            meta[k] = float(v)
                        except ValueError:
                            meta[k] = 1
                    else:
                        meta[k] = v
            return meta, parts[2].strip()
    return meta, text.strip()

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
    ingredients, cookware, steps = [], [], []
    for block in re.split(r"\n\s*\n", body):
        lines = [l for l in block.splitlines() if not l.strip().startswith("--")]
        if not lines:
            continue
        step = html.escape(" ".join(l.strip() for l in lines))

        def repl_ing(m):
            name = m.group(1).strip()
            spec = m.group(2).strip() if m.lastindex >= 2 and m.group(2) else ""
            amt_str, unit = (spec.split("%", 1) + [""])[:2] if spec else ("", "")
            amt_val = parse_amount(amt_str)
            ingredients.append((name, amt_val, amt_str.strip(), unit.strip()))
            if amt_val is not None:
                qty = f'<span class="amt" data-base="{amt_val}">{amt_str.strip()}</span> {unit.strip()}'.strip()
                return f'<span class="ing">{name} ({qty})</span>'
            return f'<span class="ing">{name}</span>'

        def repl_tool(m):
            name = m.group(1).strip()
            if name not in cookware:
                cookware.append(name)
            return f'<span class="tool">{name}</span>'

        def repl_timer(m):
            spec = m.group(2).replace("%", " ").strip()
            return f'<span class="timer">⏱ {spec}</span>'

        step = re.sub(r"@([^@#~{}\n]+?)\{([^}]*)\}", repl_ing, step)
        step = re.sub(r"@(\w+)", repl_ing, step)
        step = re.sub(r"#([^@#~{}\n]+?)\{([^}]*)\}", repl_tool, step)
        step = re.sub(r"#(\w+)", repl_tool, step)
        step = re.sub(r"~([^@#~{}\n]*?)\{([^}]*)\}", repl_timer, step)
        steps.append(step)

    return ingredients, cookware, steps

def render_recipe(meta, ingredients, cookware, steps, img_name):
    base_s = meta["servings"]
    base_s_disp = int(base_s) if float(base_s).is_integer() else base_s
    tags_html = "".join(f'<span class="tag">{html.escape(t)}</span>' for t in meta["tags"])
    img_html = f'<img class="hero" src="{img_name}" alt="{html.escape(meta["title"])}">' if img_name else ""

    ing_items = []
    for name, val, raw, unit in ingredients:
        if val is not None:
            ing_items.append(f'<li><span class="amt" data-base="{val}">{raw}</span> {html.escape(unit)} — {html.escape(name)}</li>')
        else:
            ing_items.append(f'<li>{html.escape(name)}</li>')

    tools_html = f"<h3>Utensilios</h3><p>{', '.join(html.escape(c) for c in cookware)}</p>" if cookware else ""
    steps_html = "".join(f"<li>{s}</li>" for s in steps)

    return f"""<!doctype html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(meta["title"])}</title><style>{CSS}</style></head>
<body>
<p><a href="index.html">← Volver al recetario</a></p>
<h1>{html.escape(meta["title"])}</h1>
<p class="meta">Por {html.escape(meta["author"] or "Anónimo")} {tags_html}</p>
{img_html}
<div class="scaler">
  <strong>Raciones:</strong>
  <button onclick="scale(-1)">−</button>
  <span id="servings">{base_s_disp}</span>
  <button onclick="scale(1)">+</button>
</div>
<h2>Ingredientes</h2>
<ul>{''.join(ing_items)}</ul>
{tools_html}
<h2>Preparación</h2>
<ol>{steps_html}</ol>
<script>
const base = {base_s};
let current = base;
function scale(delta) {{
  current = Math.max(1, current + delta);
  document.getElementById('servings').textContent = current;
  document.querySelectorAll('.amt').forEach(el => {{
    const v = parseFloat(el.dataset.base) * (current / base);
    el.textContent = Number.isInteger(v) ? v : +v.toFixed(1);
  }});
}}
</script>
</body></html>"""

def main():
    if OUT_DIR.exists():
        shutil.rmtree(OUT_DIR)
    OUT_DIR.mkdir(parents=True)

    index_items = []
    for path in sorted(RECIPES_DIR.rglob("*.cook")):
        meta, body = parse_frontmatter(path.read_text(encoding="utf-8"))
        if not meta["title"]:
            meta["title"] = path.stem.replace("-", " ").capitalize()
        ingredients, cookware, steps = parse_cooklang(body)

        slug = path.stem
        img_name = ""
        for ext in (".jpg", ".jpeg", ".png", ".webp"):
            candidate = path.with_suffix(ext)
            if candidate.exists():
                img_name = f"{slug}{ext}"
                shutil.copy2(candidate, OUT_DIR / img_name)
                break

        (OUT_DIR / f"{slug}.html").write_text(
            render_recipe(meta, ingredients, cookware, steps, img_name),
            encoding="utf-8",
        )
        index_items.append((slug, meta))

    cards = []
    for slug, meta in index_items:
        tags_str = " ".join(meta["tags"])
        tags_html = "".join(f'<span class="tag">{html.escape(t)}</span>' for t in meta["tags"])
        search_data = html.escape(f'{meta["title"]} {meta["author"]} {tags_str}'.lower())
        cards.append(
            f'<div class="card" data-search="{search_data}">'
            f'<a href="{slug}.html"><strong>{html.escape(meta["title"])}</strong></a>'
            f'<div class="meta">{html.escape(meta["author"])} {tags_html}</div></div>'
        )

    index_html = f"""<!doctype html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Recetario</title><style>{CSS}</style></head>
<body>
<h1>Recetario</h1>
<input type="search" id="q" placeholder="Buscar por título, autor o etiqueta..." oninput="filter()">
<div id="list">{''.join(cards)}</div>
<script>
function filter() {{
  const q = document.getElementById('q').value.toLowerCase();
  document.querySelectorAll('.card').forEach(c => {{
    c.style.display = c.dataset.search.includes(q) ? '' : 'none';
  }});
}}
</script>
</body></html>"""

    (OUT_DIR / "index.html").write_text(index_html, encoding="utf-8")
    print(f"Generadas {len(index_items)} recetas en {OUT_DIR}/")

if __name__ == "__main__":
    main()