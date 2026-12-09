# TimeLight Rock & Boulder Polish

![TimeLight Rock & Boulder Polish Before and After](docs/kls_rock_polish_hero.jpg)

Replaces Kenshi's rough, textureless small and medium boulders with smooth-normal, cleanly UV-unwrapped rock meshes at ~1.01x vanilla triangle count and 84 non-striped single-stone materials with full tangent-space normal maps.

**Works on both stock Kenshi (Ogre 1.8) and [MeitouClient](https://github.com/VlcekM/MeitouClient) (0.24.x through 0.27.x).** Zero external mod dependencies and ~200 KB zipped.

## Why Small Rocks Look Textureless in Vanilla Kenshi

1. **Macro-stretched `TERRAIN` and `TRIPLANAR` materials:** Many small and medium boulder `FoliageMesh` records (`ContourStones`, `Boulder01..17` across 37 biomes, `Boulderbig08..13` across 26 biomes, `FlatSlab01..06`, `Bouldersmall15..21`, `SmoothBoulder01..06`, `GreenGlass01..05`) use `TERRAIN` (mode 2) or `TRIPLANAR` (mode 1/5) mapping with macro cliff tiling (1 repeat per 100 to 1,667 world units). Only a tiny handful of texels stretches across an entire rock, and in MeitouClient triplanar foliage skips tangent-space normal maps completely.
2. **Hard normals and missing UVs:** Vanilla boulders use faceted shading or ship with no UVs at all (`FlatSlab01..06`, `SmoothBoulder01..06`, `GreenGlass01..05`).

## What This Mod Changes

- **40 smooth-normal, UV-unwrapped Ogre 1.8 `.mesh` files (`3,112 -> 3,140` total tris, ~1.01x vanilla):** `Bouldersmall15/18/19/20/21`, `Boulder01..07/11/12/14/16/17`, `Boulderbig08/09/10/13`, `FlatSlab01..06`, `SmoothBoulder01..06`, `GreenGlass01..05`, `Rock_LowPoly`, and `Rock_Round`.
  - 39 of 40 meshes keep their exact 1.0x vanilla triangle count with welded smooth vertex normals and full Lengyel tangents/binormals; only the 10-triangle `Bouldersmall15` gets a single subdivision (`10 -> 40` tris, matching `Bouldersmall18..21`).
  - Continuous 360-degree cylindrical-side plus planar top/bottom cap UV unwrap with pole-pinch prevention so rock grain wraps naturally around each boulder while keeping original bounds and origins.
- **84 `FoliageMesh` material overrides (`KlsRockPolish.mod`, FCS v16):** Switches affected small and medium boulder records to `material type = 0 (UV_MAPPED)` with calm natural grain scale (`0.72` to `0.95`), matte stone specular (`0.10`), and clean non-striped vanilla single-stone diffuse + normal maps (`Darkstone_Floor`, `SeaCliff_MeltLoop`, `Landtexture_Rocksurface01`, `ScarredRock`, `Bedded_Sandstone`, `PlainSandstoneLoop`, `Whitestone_Floor`, `Landtexture_Swamp_Rocksurface01`). Automatically benefits from hi-res texture packs if installed.
- **Large cliff and mesa formations untouched:** Massive terrain-scale rock formations (`span = 66` to `1,360` world units) stay in `TERRAIN` mode so they continue blending seamlessly with biome cliffs.

## Before & After Previews

![Primary rock families before and after](docs/rock_polish_qa.png)

![Additional biome variants before and after](docs/rock_polish_qa_more.png)

## Performance Impact

- **~1.01x vanilla poly count:** Only +28 triangles across all 40 rock meshes combined (`3,112 -> 3,140` tris).
- **Zero extra texture VRAM:** Reuses existing Kenshi rock diffuse and normal maps.
- **Lighter per-pixel shading:** Standard `UV_MAPPED` shading uses 1 diffuse fetch + 1 normal map fetch instead of multi-layer `TERRAIN` splat blending or 3x `TRIPLANAR` lookups.

## Install

1. Download `TimeLightRockPolish-1.0.1.zip` from the [Releases](https://github.com/pizzy00/kls-rock-polish/releases) page.
2. Extract the `KlsRockPolish` folder into your Kenshi `mods` folder so `mods/KlsRockPolish/KlsRockPolish.mod` exists.
3. Enable **TimeLight Rock & Boulder Polish** (`KlsRockPolish.mod`) in the Kenshi or MeitouClient launcher.

## Compatibility

- Zero mesh or `FoliageMesh` record overlaps tested against a 112-mod load order (`Minor Mesh Fixes`, `Reactive World`, `Slopeless`, `Fixing Clipping Issues`, `KlsHiResTextures`, etc.).
- Internal folder (`KlsRockPolish`) and plugin filename (`KlsRockPolish.mod`) stay unchanged for seamless updates on existing saves.

## Building from Source

Run `python build_rock_polish.py` with a local Kenshi installation (`data/`) and Python 3.10+ (`numpy`, `Pillow`). No Kenshi game assets are committed to this repository; only the procedural generator scripts and preview renders are stored in source control.

## License

Free and open source under the **GNU General Public License v3.0 or later** (`GPL-3.0-or-later`). See [LICENSE](LICENSE).

## About

Built by the Kenshi Live Show team (@BeepIsTooStrong). Feedback and bug reports are welcome on GitHub Issues or in our Discord.
