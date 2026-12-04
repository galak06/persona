# Recipe Card Image — Claude CLI Implementation

## What this does

Extends the **existing `worker_image.py`** so that after it generates the hero
image it also renders a styled 1080×1080 PNG recipe card and saves it as
`post_image_card.png` in the same campaign folder.

The card uses `post_image.jpg` (the just-generated hero image) as the photo
panel background. No new worker. No new DB column needed — `set_card()` and
`card_created_at` / `card_path` already exist on `RecipeRepository`.

---

## Pre-flight checklist

1. `BRAND_DIR` env var points to the dogfoodandfun brand root.
2. Badge PNG exists at `$BRAND_DIR/data/media/nalla-approved-badge.png`.
3. These packages are installed (add any missing to `requirements.txt`):
   ```
   jinja2
   html2image
   pillow
   numpy
   scipy
   ```
   Then: `pip install -r requirements.txt --break-system-packages`

---

## Step 1 — Read these files first

```
Read ALL of these files in full before making any changes:

workers/worker_image.py       ← the only file you will modify
workers/_base.py              ← run_worker() signature, do not touch
workers/_folder.py            ← campaign_folder(), badge_path(), rehydrate_recipe()
recipe_db/models.py           ← confirm card_created_at and card_path exist on RecipeRow
recipe_db/repository.py       ← confirm set_card(recipe_id, card_path) exists
templates/post_image.html     ← existing template style reference, do NOT touch
```

---

## Step 2 — Create the Jinja2 card template

Create `templates/recipe_card/card.html` with exactly this content:

```html
<!DOCTYPE html>
<html>
<head>
  <meta charset="utf-8">
  <link href="https://fonts.googleapis.com/css2?family=Nunito:wght@700;800;900&family=Fredoka+One&display=swap" rel="stylesheet">
  <style>
    *, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }
    html, body { width: 1080px; height: 1080px; overflow: hidden; background: #1E1410; }
    .card { width: 1080px; height: 1080px; display: flex; flex-direction: column; font-family: 'Nunito', sans-serif; }

    /* ── PHOTO PANEL ── */
    .photo-panel {
      width: 100%;
      height: 600px;
      position: relative;
      overflow: hidden;
      flex-shrink: 0;
    }
    .food-photo {
      width: 100%;
      height: 100%;
      object-fit: cover;
      display: block;
    }
    .photo-placeholder {
      width: 100%;
      height: 100%;
      background: linear-gradient(160deg, #7a3a0a 0%, #B5651D 50%, #D4A853 100%);
      display: flex;
      align-items: center;
      justify-content: center;
      font-size: 220px;
    }

    /* Brand pill — top-left */
    .brand-badge {
      position: absolute;
      top: 28px; left: 28px;
      background: rgba(255,255,255,0.92);
      border-radius: 40px;
      padding: 10px 24px 10px 16px;
      display: flex; align-items: center; gap: 12px;
      z-index: 4;
    }
    .brand-badge-avatar {
      width: 48px; height: 48px;
      border-radius: 50%;
      background: #B5651D;
      display: flex; align-items: center; justify-content: center;
      font-size: 24px;
    }
    .brand-badge-name { font-size: 20px; font-weight: 800; color: #B5651D; font-family: 'Nunito', sans-serif; }

    /* Nalla Approved badge — top-right, above wave */
    .nalla-badge {
      position: absolute;
      top: 8px; right: 12px;
      width: 200px; height: 200px;
      z-index: 20;
      filter: drop-shadow(4px 6px 16px rgba(0,0,0,0.5));
    }

    /* Wave */
    .wave { position: absolute; bottom: -2px; left: 0; right: 0; z-index: 3; }

    /* Spread tag */
    .spread-tag {
      position: absolute;
      bottom: 60px; right: 230px;
      z-index: 4; text-align: center;
    }
    .spread-text { font-family: 'Fredoka One', cursive; font-size: 30px; color: #fff; line-height: 1.2; text-shadow: 0 4px 16px rgba(0,0,0,0.4); }
    .spread-arrow { font-size: 44px; color: #fff; opacity: 0.9; }

    /* ── CONTENT PANEL ── */
    .content-panel { flex: 1; background: #FAF7F0; padding: 44px 48px 36px; display: flex; flex-direction: column; }

    .recipe-title { font-family: 'Fredoka One', cursive; font-size: 42px; color: #2C2C2C; line-height: 1.25; margin-bottom: 28px; }

    .meta-row { display: flex; gap: 12px; margin-bottom: 28px; flex-wrap: wrap; }
    .chip { background: #fff3e0; border: 2px solid rgba(181,101,29,0.2); border-radius: 40px; padding: 6px 20px; font-size: 20px; font-weight: 800; color: #B5651D; }
    .chip.dark { background: #B5651D; color: #fff; border-color: #B5651D; }

    .ing-wrap { display: flex; gap: 16px; flex: 1; }
    .you-will-need { display: flex; flex-direction: column; align-items: center; gap: 4px; flex-shrink: 0; width: 88px; }
    .you-will-need-text { font-family: 'Fredoka One', cursive; font-size: 30px; color: #2C2C2C; line-height: 1.1; text-align: center; }
    .you-arrow { font-size: 48px; color: #2C2C2C; margin-top: 8px; }

    .ing-list { list-style: none; padding-left: 8px; }
    .ing-item { display: flex; align-items: baseline; gap: 16px; padding: 10px 0; font-size: 26px; color: #2C2C2C; font-weight: 700; line-height: 1.35; }
    .ing-bullet { width: 14px; height: 14px; border-radius: 50%; background: #B5651D; flex-shrink: 0; margin-top: 8px; }

    .card-footer { display: flex; align-items: center; justify-content: space-between; margin-top: 20px; padding-top: 20px; border-top: 2px solid #E8E4DF; }
    .watermark { font-size: 18px; color: #bbb; letter-spacing: 1px; }
    .footer-badge { background: #B5651D; border-radius: 40px; padding: 6px 20px; font-size: 18px; font-weight: 800; color: #fff; }
  </style>
</head>
<body>
<div class="card">
  <div class="photo-panel">

    <div class="brand-badge">
      <div class="brand-badge-avatar">🐾</div>
      <div class="brand-badge-name">DogFoodAndFun</div>
    </div>

    {% if badge_b64 %}
    <img class="nalla-badge" src="data:image/png;base64,{{ badge_b64 }}" alt="Nalla Approved">
    {% endif %}

    {% if food_photo_b64 %}
    <img class="food-photo" src="data:image/jpeg;base64,{{ food_photo_b64 }}" alt="{{ recipe_name }}">
    {% else %}
    <div class="photo-placeholder">🍗</div>
    {% endif %}

    <div class="spread-tag">
      <div class="spread-text">Spread<br>the recipe</div>
      <div class="spread-arrow">↙</div>
    </div>

    <svg class="wave" viewBox="0 0 1080 80" xmlns="http://www.w3.org/2000/svg" preserveAspectRatio="none">
      <path d="M0,40 C180,80 360,0 540,40 C720,80 900,0 1080,40 L1080,80 L0,80 Z" fill="#FAF7F0"/>
    </svg>

  </div>
  <div class="content-panel">

    <h1 class="recipe-title">{{ recipe_name }}</h1>

    <div class="meta-row">
      {% for chip in meta_chips %}
      <div class="chip{% if chip.dark %} dark{% endif %}">{{ chip.label }}</div>
      {% endfor %}
    </div>

    <div class="ing-wrap">
      <div class="you-will-need">
        <div class="you-will-need-text">you<br>will<br>need</div>
        <div class="you-arrow">↓</div>
      </div>
      <ul class="ing-list">
        {% for ing in ingredients %}
        <li class="ing-item"><div class="ing-bullet"></div>{{ ing }}</li>
        {% endfor %}
      </ul>
    </div>

    <div class="card-footer">
      <div class="watermark">dogfoodandfun.com</div>
      <div class="footer-badge">🐾 Nalla Approved</div>
    </div>

  </div>
</div>
</body>
</html>
```

---

## Step 3 — Modify `workers/worker_image.py`

**Do not change** `_targets`, `_health`, or `main`. Only modify `_do_one` and
add the helper functions below it.

### 3a — Replace `_do_one` with this version

```python
def _do_one(repo: RecipeRepository, row: RecipeRow) -> str:
    """Generate the hero image, then render the recipe card from it."""
    from generators.image import generate_image

    recipe = rehydrate_recipe(row)
    brief = f"dog food recipe photo: {row.name}"
    img = generate_image(brief, alt_hint=row.name)

    folder = campaign_folder(row)
    folder.mkdir(parents=True, exist_ok=True)

    hero_path = folder / "post_image.jpg"
    hero_path.write_bytes(img.bytes_ or b"")

    ts = datetime.datetime.utcnow().isoformat()
    repo.set_image_created_at(row.id, ts)

    # ── render recipe card using the just-saved hero image ──
    try:
        png_bytes = _render_card(row, recipe, hero_path)
        card_path = folder / "post_image_card.png"
        card_path.write_bytes(png_bytes)
        rel_path = str(card_path.relative_to(campaign_folder(row).parent.parent.parent))
        repo.set_card(row.id, rel_path)
        logger.info("card saved → %s", card_path)
    except Exception:
        logger.exception("card render failed for %s — hero image still saved", row.id)

    return "image+card"
```

### 3b — Add these helpers directly below `_do_one` (before `_health`)

```python
_CARD_TEMPLATE = (
    _Path(__file__).resolve().parent.parent
    / "templates" / "recipe_card" / "card.html"
)


def _transparent_badge_b64(badge_png: _Path) -> str:
    """Load the Nalla badge PNG, flood-fill white background → transparent, return b64."""
    import base64
    import io

    import numpy as np
    from PIL import Image
    from scipy.ndimage import binary_dilation
    from scipy.ndimage import label as ndlabel

    img = Image.open(badge_png).convert("RGBA")
    data = np.array(img)

    r = data[:, :, 0].astype(int)
    g = data[:, :, 1].astype(int)
    b = data[:, :, 2].astype(int)
    brightness = (r + g + b) / 3
    saturation = (
        np.maximum(np.maximum(r, g), b) - np.minimum(np.minimum(r, g), b)
    )
    bg_candidate = (brightness > 230) & (saturation < 30)

    labeled, _ = ndlabel(bg_candidate)
    corner_labels: set[int] = set()
    for corner in [(0, 0), (0, -1), (-1, 0), (-1, -1)]:
        lv = int(labeled[corner])
        if lv > 0:
            corner_labels.add(lv)

    bg_mask = np.isin(labeled, list(corner_labels))
    bg_mask = binary_dilation(bg_mask, iterations=2) & bg_candidate

    result = data.copy()
    result[bg_mask, 3] = 0

    buf = io.BytesIO()
    Image.fromarray(result).save(buf, format="PNG")
    return base64.b64encode(buf.getvalue()).decode()


def _render_card(row: RecipeRow, recipe, hero_path: _Path) -> bytes:  # noqa: ANN001
    """Render the Jinja2 card template to a 1080×1080 PNG and return the bytes."""
    import base64
    import tempfile

    from jinja2 import Environment, FileSystemLoader, select_autoescape
    from html2image import Html2Image

    from workers._folder import badge_path

    # ── food photo: use hero image if it exists ──
    food_photo_b64: str | None = None
    if hero_path.exists():
        food_photo_b64 = base64.b64encode(hero_path.read_bytes()).decode()

    # ── badge: remove white background ──
    badge_b64: str | None = None
    bp = badge_path()
    if bp:
        try:
            badge_b64 = _transparent_badge_b64(_Path(bp))
        except Exception:
            logger.warning("badge processing failed, omitting badge")

    # ── ingredients (up to 7 lines) ──
    ingredients: list[str] = []
    for ing in (recipe.ingredients or [])[:7]:
        qty = getattr(ing, "qty", "") or ""
        name = getattr(ing, "name", "") or str(ing)
        ingredients.append(f"{qty} {name}".strip() if qty else name)

    # ── meta chips ──
    def _fmt_time(minutes: int | None) -> str:
        if not minutes:
            return "30 min"
        return f"{minutes} min" if minutes < 60 else f"{minutes // 60}h {minutes % 60}min".replace(" 0min", "")

    meta_chips = [
        {"label": f"⏱ {_fmt_time(getattr(row, 'total_minutes', None) or getattr(row, 'prep_minutes', None))}", "dark": False},
        {"label": f"🍽 {getattr(row, 'servings', '') or '3 servings'}", "dark": False},
        {"label": "🔥 Easy", "dark": False},
        {"label": "⭐ Nalla's Fave", "dark": True},
    ]

    # ── render HTML ──
    env = Environment(
        loader=FileSystemLoader(str(_CARD_TEMPLATE.parent)),
        autoescape=select_autoescape(["html"]),
    )
    html = env.get_template(_CARD_TEMPLATE.name).render(
        recipe_name=row.name,
        ingredients=ingredients,
        meta_chips=meta_chips,
        food_photo_b64=food_photo_b64,
        badge_b64=badge_b64,
    )

    # ── screenshot to PNG ──
    with tempfile.TemporaryDirectory() as tmp:
        hti = Html2Image(output_path=tmp, size=(1080, 1080))
        hti.screenshot(html_str=html, save_as="card.png")
        out = _Path(tmp) / "card.png"
        if not out.exists():
            raise RuntimeError("html2image produced no output")
        return out.read_bytes()
```

### 3c — Add these imports at the top of `worker_image.py`

These go in the existing import block — only add what is not already there:

```python
from pathlib import Path as _Path   # already present as _Path alias — confirm it is
```

No other new top-level imports needed. All heavy imports (`jinja2`, `html2image`,
`PIL`, `numpy`, `scipy`) are inside the helper functions so they don't slow down
dry-run invocations.

---

## Step 4 — Install missing dependencies

Check `requirements.txt`. Add any missing:

```
jinja2
html2image
pillow
numpy
scipy
```

Then:
```bash
pip install -r requirements.txt --break-system-packages
```

---

## Step 5 — Test

```bash
# Health check (existing)
python -m workers.worker_image --health-check

# Dry-run — lists targets, no files written
python -m workers.worker_image

# Generate one (creates both post_image.jpg AND post_image_card.png)
python -m workers.worker_image --apply --limit 1

# Specific recipe
python -m workers.worker_image --apply --seed <recipe_id>
```

Expected files in `campaigns/recipes/ready/<id>/`:
```
post_image.jpg          ← hero image (existing)
post_image_card.png     ← NEW: styled 1080×1080 recipe card
```

---

## Key decisions

| Decision | Reason |
|---|---|
| Card generation inside `_do_one`, not a new worker | User preference; single run produces both outputs |
| `hero_path` passed directly to `_render_card` | The hero was just written in the same `_do_one` call; no DB lookup needed |
| Card failure is `try/except` logged, not raised | Hero image is the primary artifact; card failure must not abort the worker |
| `food_photo_b64` uses `hero_path.exists()` | Defensive — if image bytes were empty the file may be 0 bytes |
| Badge white-bg removed via corner flood-fill | Badge PNG has baked-in white pixels (alpha=255 everywhere); threshold alone misses anti-aliased edges |
| Heavy imports inside helpers | Keeps dry-run fast; `html2image` spawns Chrome on first call |
| `repo.set_card(row.id, rel_path)` | Uses existing repo method — no DB migration needed |

---

## What NOT to touch

- `_targets` — poll predicate unchanged
- `_health` — image provider check unchanged
- `main` — unchanged
- `workers/_base.py` — unchanged
- `templates/post_image.html` — unchanged
- Any other worker file
