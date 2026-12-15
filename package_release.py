"""package_release.py: Builds clean v1.0.1 release zips, SHA256SUMS, and platform drafts."""
import hashlib
import shutil
import zipfile
from pathlib import Path

ROOT = Path(r"C:\Users\PatrickMcKee\Documents\Dev-Fun\kls-rock-polish")
OUT_MOD = ROOT / "out" / "KlsRockPolish"
REL = ROOT / "release"
DOCS = ROOT / "docs"
VER = "1.0.3"

REL.mkdir(parents=True, exist_ok=True)

src_lic = Path(r"C:\Users\PatrickMcKee\Documents\Dev-Fun\timelight-bounce\LICENSE")
if src_lic.is_file() and not (ROOT / "LICENSE").is_file():
    shutil.copy2(src_lic, ROOT / "LICENSE")

shutil.copy2(DOCS / "kls_rock_polish_hero.jpg", REL / "kls_rock_polish_hero.jpg")

# 1. Build main mod zip: TimeLightRockPolish-1.0.1.zip (extracts to KlsRockPolish/ for save compatibility)
main_zip = REL / f"TimeLightRockPolish-{VER}.zip"
with zipfile.ZipFile(main_zip, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
    for p in sorted(OUT_MOD.rglob("*")):
        if p.is_file():
            arc = "KlsRockPolish/" + str(p.relative_to(OUT_MOD)).replace("\\", "/")
            zf.write(p, arcname=arc)

# 2. Build source zip
src_zip = REL / f"TimeLightRockPolish-{VER}-source.zip"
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
    f"""TimeLight Rock & Boulder Polish {VER} for **stock Kenshi (Ogre 1.8) and MeitouClient (0.24.x through 0.29.x)**: fixes 40 textureless small and medium boulders with welded smooth normals, clean cylindrical-plus-cap UVs at ~1.01x vanilla triangle count, and 84 non-striped single-stone `UV_MAPPED` materials with full tangent-space normal maps.

![TimeLight Rock & Boulder Polish Before and After](https://raw.githubusercontent.com/pizzy00/kls-rock-polish/main/docs/kls_rock_polish_hero.jpg)

### What's New in 1.0.3 (Diffuse Grain Visibility Fix & Meitou 0.29.0 Verified)
- **Replaced flat diffuse on dark/contour/dune small boulders:** Swapped nearly flat `Road_NewTex_Stones02_DIF.dds` (`std = 6.6`) on dark small boulders, `ContourStones`, and `DUNE_Boulder` records to real-grain, non-striped `ScarredRock_DIF.dds` (`std = 24.5`) + `ScarredRock_NML.dds` (`tile = 0.90`) so rock texture stays clearly visible in shade, fog, night lighting, and gameplay camera distances.
- **Verified on MeitouClient 0.29.0:** Confirmed all `40/40` meshes and `84/84` `FoliageMesh` overrides load cleanly through MeitouClient 0.29.0 with 0 conflicts across a 126-mod load order.
- **Same ~1.01x Vanilla Poly Count (`3,112 -> 3,140` tris):** 39 of 40 rock meshes stay at exact 1.0x vanilla triangle count with welded smooth normals and clean UVs; only the 10-tri `Bouldersmall15` is subdivided once to 40 tris. Drop-in save-compatible update (`KlsRockPolish.mod`).

### Install
1. Download **{main_zip.name}** below (or subscribe on [Steam Workshop](https://steamcommunity.com/sharedfiles/filedetails/?id=3853244974)).
2. Extract the `KlsRockPolish` folder into your Kenshi `mods` directory (`mods/KlsRockPolish/KlsRockPolish.mod`).
3. Enable **TimeLight Rock & Boulder Polish** in the Kenshi or MeitouClient launcher.

### Beta / Work in Progress & AI Disclosure
- **Beta / WIP:** This mod is an active work in progress and there may be bugs. Please report any bugs or biome blending feedback in the official MeitouClient Modding Discord: https://discord.gg/uz6HxCxSWx
- **AI Disclosure:** Built with AI-assisted coding and tooling. Full generator source code is open and public on GitHub under GPL-3.0-or-later.

SHA-256:
- `{main_zip.name}`: `{s_main}`
- `{src_zip.name}`: `{s_src}`
- `KlsRockPolish/KlsRockPolish.mod`: `{s_mod}`
""",
    encoding="utf-8",
)

(REL / "discord-rock-polish-announce.txt").write_text(
    """**TimeLight Rock & Boulder Polish v1.0.3 [Kenshi & MeitouClient]** is live!

What's improved in v1.0.3:
- **Real diffuse stone grain on dark/contour/dune small boulders:** Replaced nearly flat `Road_NewTex_Stones02_DIF` (`std = 6.6`) with real-grain, non-striped `ScarredRock_DIF` (`std = 24.5`) + `ScarredRock_NML` (`tile = 0.90`) so dark boulders stay visibly textured even in shade, fog, night lighting, and normal camera distances.
- **Verified on MeitouClient 0.29.0 & stock Kenshi:** 40 smooth-normal UV meshes (`3,112 -> 3,140` total tris, ~1.01x vanilla), 84 `UV_MAPPED` material overrides, 152 KB zip, 0 MB extra texture VRAM, drop-in save-compatible update.

**Beta / WIP & AI Disclosure:** Active work in progress (beta) and there may be bugs. Built with AI-assisted coding and tooling (full GPL-3.0 generator source on GitHub). Report bugs in the MeitouClient Modding Discord: <https://discord.gg/uz6HxCxSWx>

Steam Workshop: <https://steamcommunity.com/sharedfiles/filedetails/?id=3853244974>
GitHub + zip + GPL-3.0 source: <https://github.com/pizzy00/kls-rock-polish/releases/tag/v1.0.3>
More show mods: <https://beepistoostrong.com/mods.html>
""",
    encoding="utf-8",
)

(REL / "nexus-page-rock-polish.txt").write_text(
    f"""NEXUS MODS PAGE DRAFT: TimeLight Rock & Boulder Polish {VER}
===========================================================
Account: BeepIsTooStrong
Game: Kenshi
Name: TimeLight Rock and Boulder Polish
Version: {VER}
Category: Visuals and Graphics (or Models and Textures)
Summary (one line): Fixes 40 textureless small and medium boulders with welded smooth normals, clean UVs at ~1.01x vanilla triangle count, and 84 non-striped normal-mapped stone materials (stock Kenshi & MeitouClient).
Tags: Visuals and Graphics, Models and Textures, Environment, Immersion, Bug Fixes
Requirements: Stock Kenshi or MeitouClient (no other mod dependencies)
Permissions: GPL-3.0-or-later (generator source included). Uses vanilla Kenshi textures.

Files to upload (from kls-rock-polish/release/):
- Main file: {main_zip.name}
- Optional file: {src_zip.name} (GPL-3.0 generator source)
- Main image / thumbnail: kls_rock_polish_hero.jpg
- Gallery images: docs/rock_polish_qa.png, docs/rock_polish_qa_more.png

--- BBCODE DESCRIPTION ---

[size=5][b]TimeLight Rock & Boulder Polish[/b][/size]
Fixes the smooth, blocky, textureless small and medium boulders scattered across Kenshi's wasteland without inflating poly counts. Works on [b]both stock Kenshi (Ogre 1.8) and MeitouClient (0.24.x through 0.27.x)[/b] with zero extra texture VRAM and zero dependencies.

[size=4][b]What This Mod Fixes[/b][/size]
[list]
[*][b]40 Smooth-Normal UV Rock Meshes (~1.01x Vanilla Poly Count):[/b] Upgrades [i]Bouldersmall15..21[/i], [i]Boulder01..17[/i], [i]Boulderbig08..13[/i], [i]FlatSlab01..06[/i], [i]SmoothBoulder01..06[/i], [i]GreenGlass01..05[/i], [i]Rock_LowPoly[/i], and [i]Rock_Round[/i] with welded smooth normals, continuous cylindrical-side plus flat-cap UVs, and full tangents/binormals. 39 of 40 meshes stay at exact 1.0x vanilla triangle count; only the 10-tri [i]Bouldersmall15[/i] is subdivided once to 40 tris (3,112 -> 3,140 total tris).
[*][b]84 Clean Non-Striped Stone Materials:[/b] Converts macro-stretched [i]TERRAIN[/i] (1 tile per 1,667 units) and [i]TRIPLANAR[/i] small boulders to [i]UV_MAPPED[/i] with calm 0.72x to 0.95x rock grain scale and clean vanilla single-stone diffuse + normal maps (no striped dry-mud or cobble-pile patterns).
[*][b]Large Cliff Formations Untouched:[/b] Massive terrain-scale cliffs and mesas remain in [i]TERRAIN[/i] mode so they keep blending smoothly into biome hills.
[*][b]Virtually Zero Performance Hit:[/b] ~195 KB zipped, 0 MB extra texture VRAM, automatically benefits from any hi-res rock texture pack, and uses lighter per-pixel shading than triplanar or terrain-blended foliage.
[/list]

[size=4][b]Install[/b][/size]
Extract the [i]KlsRockPolish[/i] folder from [i]{main_zip.name}[/i] into your Kenshi [i]mods[/i] folder, then enable [i]KlsRockPolish.mod[/i] in the launcher.

[size=4][b]Source & Compatibility[/b][/size]
Tested with 0 conflicts across a 112-mod load order (including Minor Mesh Fixes, Reactive World, Slopeless, and Fixing Clipping Issues).
GitHub & GPL-3.0 generator source: [url=https://github.com/pizzy00/kls-rock-polish]github.com/pizzy00/kls-rock-polish[/url]

[size=4][b]Beta / Work in Progress & AI Disclosure[/b][/size]
[b]Beta / WIP:[/b] This mod is an active work in progress and there may be bugs. Please report any bugs, visual glitches, or biome blending feedback in the MeitouClient Modding Discord: [url=https://discord.gg/uz6HxCxSWx]https://discord.gg/uz6HxCxSWx[/url]
[b]AI Disclosure:[/b] Built with AI-assisted coding and tooling. Full generator source code is open and public on GitHub (GPL-3.0-or-later).

[size=4][b]About[/b][/size]
Built by the Kenshi Live Show team (@BeepIsTooStrong). Feedback and bug reports are welcome on GitHub or in Discord.
""",
    encoding="utf-8",
)

(REL / "workshop-rock-polish-desc.txt").write_text(
    """[h1]TimeLight Rock & Boulder Polish[/h1]
Fixes Kenshi's rough, textureless small and medium boulders with welded smooth normals, clean cylindrical-plus-cap UVs at ~1.01x vanilla triangle count, and 84 non-striped normal-mapped stone materials.

[b]Works on both stock Kenshi and MeitouClient.[/b] Only ~195 KB, zero extra texture VRAM, and zero external mod dependencies.

[h2]What It Fixes[/h2]
[list]
[*][b]40 Smooth-Normal UV Meshes (~1.01x Vanilla Tris):[/b] 39 of 40 rock meshes stay at their exact 1.0x vanilla triangle count with welded smooth normals, clean UVs, and tangents/binormals; only the 10-tri Bouldersmall15 is subdivided once to 40 tris (3,112 -> 3,140 total tris).
[*][b]84 Clean Non-Striped Stone Materials:[/b] Fixes macro-stretched TERRAIN (1 tile per 1,667 units) and TRIPLANAR small boulders across 37-45 biomes with natural single-stone scale and full tangent-space normal maps.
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
