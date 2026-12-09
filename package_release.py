"""package_release.py: Builds clean v1.0.0 release zips, SHA256SUMS, and platform drafts."""
import hashlib
import shutil
import zipfile
from pathlib import Path

ROOT = Path(r"C:\Users\PatrickMcKee\Documents\Dev-Fun\kls-rock-polish")
OUT_MOD = ROOT / "out" / "KlsRockPolish"
REL = ROOT / "release"
DOCS = ROOT / "docs"
VER = "1.0.0"

REL.mkdir(parents=True, exist_ok=True)

# Copy GPL-3.0 LICENSE from sibling TimeLight mod
src_lic = Path(r"C:\Users\PatrickMcKee\Documents\Dev-Fun\timelight-bounce\LICENSE")
if src_lic.is_file() and not (ROOT / "LICENSE").is_file():
    shutil.copy2(src_lic, ROOT / "LICENSE")

# Copy hero thumbnail into release/
shutil.copy2(DOCS / "kls_rock_polish_hero.jpg", REL / "kls_rock_polish_hero.jpg")

# 1. Build main mod zip: KlsRockPolish-1.0.0.zip (extracts to KlsRockPolish/...)
main_zip = REL / f"KlsRockPolish-{VER}.zip"
with zipfile.ZipFile(main_zip, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
    for p in sorted(OUT_MOD.rglob("*")):
        if p.is_file():
            arc = "KlsRockPolish/" + str(p.relative_to(OUT_MOD)).replace("\\", "/")
            zf.write(p, arcname=arc)

# 2. Build source zip: KlsRockPolish-1.0.0-source.zip (scripts + docs only, no Kenshi assets)
src_zip = REL / f"KlsRockPolish-{VER}-source.zip"
SRC_FILES = [
    "README.md",
    "CHANGELOG.md",
    "LICENSE",
    ".gitignore",
    "build_rock_polish.py",
    "render_qa_sheet.py",
    "build_hero_thumbnail.py",
    "deploy_rock_polish.py",
    "package_release.py",
    "docs/kls_rock_polish_hero.jpg",
    "docs/rock_polish_qa.png",
    "docs/rock_polish_qa_more.png",
]
with zipfile.ZipFile(src_zip, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
    for rel_f in SRC_FILES:
        p = ROOT / rel_f
        if p.is_file():
            zf.write(p, arcname=f"kls-rock-polish-{VER}/{rel_f}")

def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    h.update(p.read_bytes())
    return h.hexdigest()

s_main = sha256_file(main_zip)
s_src = sha256_file(src_zip)
s_mod = sha256_file(OUT_MOD / "KlsRockPolish.mod")

(REL / "SHA256SUMS.txt").write_text(
    f"{s_main}  {main_zip.name}\n"
    f"{s_src}  {src_zip.name}\n"
    f"{s_mod}  KlsRockPolish/KlsRockPolish.mod\n",
    encoding="utf-8",
)

(REL / "RELEASE_NOTES.md").write_text(
    f"""KLS Rock & Boulder Polish {VER} for **stock Kenshi (Ogre 1.8) and MeitouClient (0.24.x through 0.27.x)**: replaces 40 ultra-low-poly, textureless small and medium boulder meshes with sculpted, UV-unwrapped rock geometry and converts 84 `TERRAIN` and `TRIPLANAR` `FoliageMesh` records to clean single-stone `UV_MAPPED` materials with full tangent-space normal maps.

![KLS Rock & Boulder Polish Before and After](https://raw.githubusercontent.com/pizzy00/kls-rock-polish/main/docs/kls_rock_polish_hero.jpg)

### Highlights
- **40 Sculpted Rock Meshes (`3,112 -> 25,676` tris):** Upgrades `Bouldersmall15/18/19/20/21`, `Boulder01..07/11/12/14/16/17`, `Boulderbig08/09/10/13`, `FlatSlab01..06`, `SmoothBoulder01..06`, `GreenGlass01..05`, `Rock_LowPoly`, and `Rock_Round` with shape-matched geological sculpting and original bounds preserved.
- **Shape-Following Cylindrical + Flat-Cap UVs:** Eliminates harsh box-cut seams and pole pinching so rock grain and bedding lines wrap naturally around every boulder with smooth normals, tangents, and binormals.
- **84 Clean Material Overrides (`KlsRockPolish.mod`):** Replaces macro-stretched `TERRAIN` (1 tile per 1,667 units) and `TRIPLANAR` (no normal maps in Meitou) small boulders with calm `0.72` to `0.95` tiling and clean single-stone vanilla diffuse + normal maps.
- **Zero Extra Texture VRAM & Zero Conflicts:** Reuses vanilla Kenshi textures (automatically benefits from hi-res packs like `KlsHiResTextures`), ~1.18 MB total, verified `40/40` meshes and `84/84` records in MeitouClient 0.26.2 with 0 overlaps across a 112-mod load order.

### Install
1. Download **{main_zip.name}** below.
2. Extract the `KlsRockPolish` folder into your Kenshi `mods` directory (`mods/KlsRockPolish/KlsRockPolish.mod`).
3. Enable **KLS Textureless Rock & Boulder Polish** in the Kenshi or MeitouClient launcher.

SHA-256:
- `{main_zip.name}`: `{s_main}`
- `{src_zip.name}`: `{s_src}`
- `KlsRockPolish/KlsRockPolish.mod`: `{s_mod}`
""",
    encoding="utf-8",
)

(REL / "discord-rock-polish-announce.txt").write_text(
    """**KLS Rock & Boulder Polish v1.0.0** is out for **both stock Kenshi and MeitouClient**!

Fixes the smooth, rough low-poly textureless small and medium boulders scattered across Kenshi's biomes:
- **40 sculpted Ogre 1.8 rock meshes** (`Bouldersmall`, `Boulder`, `Boulderbig`, `FlatSlab`, `SmoothBoulder`, `GreenGlass`, `Rock_LowPoly`, `Rock_Round`), upgraded from 10 to 52 triangles up to ~440 to 832 triangles with shape-matched geological sculpting and continuous cylindrical + cap UVs.
- **84 clean `UV_MAPPED` material overrides** (`KlsRockPolish.mod`), replacing macro-stretched `TERRAIN` and `TRIPLANAR` boulders with natural single-stone grain and full tangent-space normal maps.
- **Virtually zero performance hit:** ~1.18 MB total, 0 MB extra texture VRAM (reuses vanilla or hi-res rock textures), and lighter per-pixel shading than triplanar/terrain blending.

Download (GitHub + zip + GPL-3.0 source): <https://github.com/pizzy00/kls-rock-polish/releases/tag/v1.0.0>
More show mods: <https://beepistoostrong.com/mods.html>
""",
    encoding="utf-8",
)

(REL / "nexus-page-rock-polish.txt").write_text(
    f"""NEXUS MODS PAGE DRAFT: KLS Rock & Boulder Polish {VER}
=====================================================
Account: BeepIsTooStrong
Game: Kenshi
Name: KLS Textureless Rock and Boulder Polish
Version: {VER}
Category: Visuals and Graphics (or Models and Textures)
Summary (one line): Replaces 40 low-poly, textureless small and medium boulders with cleanly sculpted, UV-unwrapped rock meshes and 84 normal-mapped stone materials (works on stock Kenshi and MeitouClient).
Tags: Visuals and Graphics, Models and Textures, Environment, Immersion, Bug Fixes
Requirements: Stock Kenshi or MeitouClient (no other mod dependencies)
Permissions: GPL-3.0-or-later (generator source included). Uses vanilla Kenshi textures.
Generative AI disclosure: Tick "AI-Generated, mod page descriptions/media" if applicable.

Files to upload (from kls-rock-polish/release/):
- Main file: {main_zip.name}
- Optional file: {src_zip.name} (GPL-3.0 generator source)
- Main image / thumbnail: kls_rock_polish_hero.jpg
- Gallery images: docs/rock_polish_qa.png, docs/rock_polish_qa_more.png

--- BBCODE DESCRIPTION ---

[size=5][b]KLS Textureless Rock & Boulder Polish[/b][/size]
Fixes the smooth, blocky, textureless small and medium boulders scattered across Kenshi's wasteland. Works on [b]both stock Kenshi (Ogre 1.8) and MeitouClient (0.24.x through 0.27.x)[/b] with zero extra texture VRAM and zero dependencies.

[size=4][b]What Causes Textureless Rocks in Vanilla Kenshi?[/b][/size]
[list]
[*]Dozens of small and medium boulder [i]FoliageMesh[/i] records across 37 to 45 biomes use [i]TERRAIN[/i] or [i]TRIPLANAR[/i] mapping with cliff-scale tiling (1 texture repeat per 100 to 1,667 world units), stretching just a few texels across an entire rock and skipping normal maps on triplanar meshes in MeitouClient.
[*]Many of these boulders are 10 to 52 triangle blocks, and [i]FlatSlab[/i], [i]SmoothBoulder[/i], and [i]GreenGlass[/i] ship with no UVs at all.
[/list]

[size=4][b]What This Mod Fixes[/b][/size]
[list]
[*][b]40 Sculpted Ogre 1.8 Rock Meshes:[/b] Upgrades [i]Bouldersmall15..21[/i], [i]Boulder01..17[/i], [i]Boulderbig08..13[/i], [i]FlatSlab01..06[/i], [i]SmoothBoulder01..06[/i], [i]GreenGlass01..05[/i], [i]Rock_LowPoly[/i], and [i]Rock_Round[/i] with restrained shape-matched sculpting, continuous cylindrical-side plus flat-cap UVs, smooth normals, tangents, and binormals (original bounds and origins preserved).
[*][b]84 Clean UV-Mapped Material Overrides:[/b] Converts affected small and medium boulder records to [i]UV_MAPPED[/i] with calm 0.72x to 0.95x rock grain scale, matte stone specular, and clean single-stone vanilla diffuse + normal maps.
[*][b]Large Cliff Formations Untouched:[/b] Massive terrain-scale cliffs and mesas remain in [i]TERRAIN[/i] mode so they keep blending smoothly into biome hills.
[*][b]Virtually Zero Performance Hit:[/b] Only ~1.18 MB total, 0 MB extra texture VRAM, automatically benefits from any hi-res rock texture pack, and uses lighter per-pixel shading than triplanar or terrain-blended foliage.
[/list]

[size=4][b]Install[/b][/size]
Extract the [i]KlsRockPolish[/i] folder from [i]{main_zip.name}[/i] into your Kenshi [i]mods[/i] folder, then enable [i]KlsRockPolish.mod[/i] in the launcher.

[size=4][b]Source & Compatibility[/b][/size]
Tested with 0 conflicts across a 112-mod load order (including Minor Mesh Fixes, Reactive World, Slopeless, and Fixing Clipping Issues).
GitHub & GPL-3.0 generator source: [url=https://github.com/pizzy00/kls-rock-polish]github.com/pizzy00/kls-rock-polish[/url]

[size=4][b]About[/b][/size]
Built by the Kenshi Live Show team (@BeepIsTooStrong). Feedback and bug reports are welcome in the comments or on GitHub.
""",
    encoding="utf-8",
)

(REL / "workshop-rock-polish-desc.txt").write_text(
    """[h1]KLS Textureless Rock & Boulder Polish[/h1]
Replaces Kenshi's rough, low-poly, textureless small and medium boulders with cleanly sculpted, UV-unwrapped rock meshes and 84 normal-mapped single-stone materials.

[b]Works on both stock Kenshi and MeitouClient.[/b] Only ~1.18 MB, zero extra texture VRAM, and zero external mod dependencies.

[h2]What It Fixes[/h2]
[list]
[*][b]40 Sculpted Rock Meshes:[/b] Upgrades Bouldersmall15..21, Boulder01..17, Boulderbig08..13, FlatSlab01..06, SmoothBoulder01..06, GreenGlass01..05, Rock_LowPoly, and Rock_Round from 10-52 tri blocks into clean, shape-matched stone meshes with smooth normals, tangents, binormals, and continuous cylindrical + cap UVs.
[*][b]84 Clean UV-Mapped Materials:[/b] Fixes macro-stretched TERRAIN (1 tile per 1,667 units) and TRIPLANAR small boulders across 37-45 biomes with natural stone scale and full tangent-space normal maps.
[*][b]Large Cliffs Preserved:[/b] Massive terrain-scale cliffs and mesas stay in TERRAIN mode so they blend naturally into biome slopes.
[*][b]Zero Performance Hit:[/b] Reuses existing vanilla (or your installed hi-res) rock textures with lighter per-pixel shading than triplanar/terrain foliage.
[/list]

[h2]Compatibility[/h2]
Tested with 0 conflicts across a 112-mod load order (Minor Mesh Fixes, Reactive World, Slopeless, Fixing Clipping Issues, and hi-res texture packs). Safe to add or remove mid-save.

GitHub & GPL-3.0 source: https://github.com/pizzy00/kls-rock-polish
Built by the Kenshi Live Show team (@BeepIsTooStrong).
""",
    encoding="utf-8",
)

print(f"Packaged {main_zip.name} ({main_zip.stat().st_size // 1024} KB) and {src_zip.name} ({src_zip.stat().st_size // 1024} KB)")
print("SHA256SUMS:\n" + (REL / "SHA256SUMS.txt").read_text())
