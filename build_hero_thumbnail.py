"""build_hero_thumbnail.py: Renders a crisp 1280x720 side-by-side Before vs After hero
thumbnail for Discord, GitHub, Nexus Mods, Steam Workshop, and beepistoostrong.com.
"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, r"C:\Users\PatrickMcKee\Documents\Dev-Fun\kls-rock-polish")
import render_qa_sheet as R

OUT_DIR = Path(r"C:\Users\PatrickMcKee\Documents\Dev-Fun\kls-rock-polish")
DOCS_DIR = OUT_DIR / "docs"
DOCS_DIR.mkdir(parents=True, exist_ok=True)


def load_font(size: int, bold: bool = False):
    cands = (
        [r"C:\Windows\Fonts\segoeuib.ttf", r"C:\Windows\Fonts\arialbd.ttf"]
        if bold
        else [r"C:\Windows\Fonts\segoeui.ttf", r"C:\Windows\Fonts\arial.ttf"]
    )
    for c in cands:
        if Path(c).is_file():
            return ImageFont.truetype(c, size)
    return ImageFont.load_default()


def main():
    W, H = 1280, 720
    canvas = Image.new("RGB", (W, H), (16, 18, 22))
    draw = ImageDraw.Draw(canvas)

    # Subtle vertical gradient background
    arr = np.zeros((H, W, 3), dtype=np.uint8)
    for y in range(H):
        t = y / (H - 1)
        arr[y, :, 0] = int(16 + 10 * t)
        arr[y, :, 1] = int(18 + 9 * t)
        arr[y, :, 2] = int(22 + 8 * t)
    canvas = Image.fromarray(arr)
    draw = ImageDraw.Draw(canvas)

    # Load textures
    data_dds = {p.name.lower(): p for p in R.DATA.rglob("*.dds")}
    mod_dds = {}
    for mp in sorted(R.MODS.glob("KlsHiRes*")):
        for p in mp.rglob("*.dds"):
            mod_dds[p.name.lower()] = p

    def load_tex(fn):
        p = mod_dds.get(fn.lower()) or data_dds.get(fn.lower())
        im = Image.open(p).convert("RGB").resize((512, 512), Image.LANCZOS)
        return np.asarray(im, dtype=np.float32) / 255.0

    # Top banner
    f_title = load_font(38, bold=True)
    f_sub = load_font(20, bold=False)
    f_badge = load_font(22, bold=True)
    f_cap = load_font(16, bold=True)

    draw.rectangle([0, 0, W, 94], fill=(12, 14, 18))
    draw.line([0, 94, W, 94], fill=(214, 146, 56), width=2)
    draw.text((34, 14), "TIMELIGHT ROCK & BOULDER POLISH", font=f_title, fill=(245, 240, 232))
    draw.text(
        (36, 60),
        "40 Smooth-Normal UV Meshes (~1.01x Vanilla Tris)  |  84 Clean Stone Materials  |  Vanilla Kenshi & Meitou",
        font=f_sub,
        fill=(214, 166, 94),
    )

    # Column headers: LEFT = BEFORE (Vanilla), RIGHT = AFTER (TimeLight)
    hdr_y = 108
    draw.rounded_rectangle([28, hdr_y, 620, hdr_y + 40], radius=6, fill=(58, 26, 26), outline=(185, 78, 72), width=2)
    draw.text((140, hdr_y + 6), "BEFORE: Vanilla Textureless Blocks", font=f_badge, fill=(255, 168, 160))

    draw.rounded_rectangle([660, hdr_y, 1252, hdr_y + 40], radius=6, fill=(22, 52, 34), outline=(78, 195, 118), width=2)
    draw.text((735, hdr_y + 6), "AFTER: TimeLight Rock Polish (Smooth + UV)", font=f_badge, fill=(152, 255, 182))

    # Center gold divider
    draw.line([W // 2, 108, W // 2, H - 24], fill=(214, 146, 56), width=3)

    # 4 strongest rock pairs in a 2x2 grid on each side (Left 2x2 = Before, Right 2x2 = After)
    HERO_ROCKS = [
        ("Boulder04.mesh", "Landtexture_Rocksurface01_DIF.dds", "ScarredRock_NML.dds", 0.88, "Boulder04 (48 tris, 1x)"),
        ("FlatSlab01.mesh", "Landtexture_Rocksurface01_DIF.dds", "Bedded_Sandstone_NML.dds", 0.78, "FlatSlab01 (52 tris, 1x)"),
        ("Bouldersmall15.mesh", "Road_NewTex_Stones02_DIF.dds", "ScarredRock_NML.dds", 0.85, "Bouldersmall15 (10 -> 40 tris)"),
        ("Boulderbig08.mesh", "ScarredRock_DIF.dds", "ScarredRock_NML.dds", 0.95, "Boulderbig08 (110 tris, 1x)"),
    ]

    cell_w, cell_h = 286, 254
    gap_x, gap_y = 20, 18
    top_y = 162

    for idx, (mname, dif_fn, nml_fn, tile, caption) in enumerate(HERO_ROCKS):
        r, c = divmod(idx, 2)
        v_src = next(R.DATA.rglob(mname))
        m_src = next(R.OUT_MOD.rglob(mname))
        dif = load_tex(dif_fn)
        nml = load_tex(nml_fn)
        v0, n0, u0, t0, b0, f0 = R.load_full_mesh(v_src)
        v1, n1, u1, t1, b1, f1 = R.load_full_mesh(m_src)

        im_b = R.rasterize_rock(v0, n0, u0, t0, b0, f0, dif, nml, tile, simulated_before=True, W=cell_w, H=cell_h - 28)
        im_a = R.rasterize_rock(v1, n1, u1, t1, b1, f1, dif, nml, tile, simulated_before=False, W=cell_w, H=cell_h - 28)

        # Left side (Before)
        lx = 28 + c * (cell_w + gap_x)
        ly = top_y + r * (cell_h + gap_y)
        draw.rectangle([lx - 1, ly - 1, lx + cell_w, ly + cell_h], outline=(72, 46, 46), width=1, fill=(20, 22, 26))
        canvas.paste(im_b, (lx, ly))
        draw.rectangle([lx, ly + cell_h - 28, lx + cell_w, ly + cell_h], fill=(22, 18, 20))
        draw.text((lx + 10, ly + cell_h - 24), f"{mname[:-5]} ({len(f0)} tris)", font=f_cap, fill=(220, 155, 150))

        # Right side (After)
        rx = 660 + c * (cell_w + gap_x)
        ry = top_y + r * (cell_h + gap_y)
        draw.rectangle([rx - 1, ry - 1, rx + cell_w, ry + cell_h], outline=(46, 86, 60), width=1, fill=(20, 22, 26))
        canvas.paste(im_a, (rx, ry))
        draw.rectangle([rx, ry + cell_h - 28, rx + cell_w, ry + cell_h], fill=(16, 24, 20))
        draw.text((rx + 10, ry + cell_h - 24), caption, font=f_cap, fill=(155, 240, 180))

    hero_jpg = DOCS_DIR / "kls_rock_polish_hero.jpg"
    canvas.save(hero_jpg, quality=93, optimize=True)
    # Also copy QA sheets to docs/
    import shutil
    shutil.copy2(OUT_DIR / "rock_polish_qa.png", DOCS_DIR / "rock_polish_qa.png")
    shutil.copy2(OUT_DIR / "rock_polish_qa_more.png", DOCS_DIR / "rock_polish_qa_more.png")
    print(f"Saved hero thumbnail: {hero_jpg} ({hero_jpg.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
