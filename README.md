# KLS Rock & Boulder Polish

![KLS Rock & Boulder Polish Before and After](docs/kls_rock_polish_hero.jpg)

Replaces Kenshi's rough, low-poly, textureless small and medium boulders with cleanly sculpted, UV-unwrapped rock meshes and shape-matched single-stone materials with full tangent-space normal maps.

**Works on both stock Kenshi (Ogre 1.8) and [MeitouClient](https://github.com/VlcekM/MeitouClient) (0.24.x through 0.27.x).** Zero external mod dependencies and ~1.18 MB total.

## Why Small Rocks Look Textureless in Vanilla Kenshi

1. **Macro-stretched `TERRAIN` and `TRIPLANAR` materials:** Many small and medium boulder `FoliageMesh` records (`ContourStones`, `Boulder01..17` across 37 biomes, `Boulderbig08..13` across 26 biomes, `FlatSlab01..06`, `Bouldersmall15..21`, `SmoothBoulder01..06`, `GreenGlass01..05`) use `TERRAIN` (mode 2) or `TRIPLANAR` (mode 1/5) mapping with macro cliff tiling (1 repeat per 100 to 1,667 world units). Only a tiny handful of texels stretches across an entire rock, and in MeitouClient triplanar foliage skips tangent-space normal maps completely.
2. **Ultra-low-poly block geometry:** `Bouldersmall15` is 10 triangles, `Bouldersmall18..21` and `Boulder01..17` are 38 to 48 triangles, and `FlatSlab01..06`, `SmoothBoulder01..06`, and `GreenGlass01..05` have no UVs at all.

## What This Mod Changes

- **40 sculpted Ogre 1.8 `.mesh` files (`3,112 -> 25,676` total tris):** `Bouldersmall15/18/19/20/21`, `Boulder01..07/11/12/14/16/17`, `Boulderbig08/09/10/13`, `FlatSlab01..06`, `SmoothBoulder01..06`, `GreenGlass01..05`, `Rock_LowPoly`, and `Rock_Round`.
  - Restrained, shape-matched geological sculpting per rock family (flat tops preserved on `FlatSlab`, genuinely smooth rounded contours on `SmoothBoulder`, crisp faceted crystal planes on `GreenGlass`).
  - Continuous 360-degree cylindrical-side plus planar top/bottom cap UV unwrap with pole-pinch prevention so rock grain and strata wrap naturally around each boulder with smooth normals, tangents, and binormals.
  - Preserves original mesh bounds and origins so rocks never float or sink.
- **84 `FoliageMesh` material overrides (`KlsRockPolish.mod`, FCS v16):** Switches affected small and medium boulder records to `material type = 0 (UV_MAPPED)` with calm natural grain scale (`0.72` to `0.95`), dry matte rock specular (`0.10`), and clean vanilla single-stone diffuse + normal maps (automatically benefits from hi-res texture packs if installed).
- **Large cliff and mesa formations untouched:** Massive terrain-scale rock formations (`span = 66` to `1,360` world units) stay in `TERRAIN` mode so they continue blending seamlessly with biome cliffs.

## Before & After Previews

![Primary rock families before and after](docs/rock_polish_qa.png)

![Additional biome variants before and after](docs/rock_polish_qa_more.png)

## Performance Impact

- **Zero extra texture VRAM:** Reuses existing Kenshi rock diffuse and normal maps. Only ~1.18 MB of mesh vertex/index buffers total.
- **Negligible geometry cost:** Averages ~640 instanced triangles per rock mesh.
- **Lighter per-pixel shading:** Standard `UV_MAPPED` shading uses 1 diffuse fetch + 1 normal map fetch instead of multi-layer `TERRAIN` splat blending or 3x `TRIPLANAR` lookups.

## Install

1. Download `KlsRockPolish-1.0.0.zip` from the [Releases](https://github.com/pizzy00/kls-rock-polish/releases) page.
2. Extract the `KlsRockPolish` folder into your Kenshi `mods` folder so `mods/KlsRockPolish/KlsRockPolish.mod` exists.
3. Enable **KLS Textureless Rock & Boulder Polish** (`KlsRockPolish.mod`) in the Kenshi or MeitouClient launcher.

## Compatibility

- Zero mesh or `FoliageMesh` record overlaps tested against a 112-mod load order (`Minor Mesh Fixes`, `Reactive World`, `Slopeless`, `Fixing Clipping Issues`, `KlsHiResTextures`, etc.).
- Works standalone with stock Kenshi textures or paired with any rock texture replacer.

## Building from Source

Run `python build_rock_polish.py` with a local Kenshi installation (`data/`) and Python 3.10+ (`numpy`, `Pillow`). No Kenshi game assets are committed to this repository; only the procedural generator scripts and preview renders are stored in source control.

## License

Free and open source under the **GNU General Public License v3.0 or later** (`GPL-3.0-or-later`). See [LICENSE](LICENSE).

## About

Built by the Kenshi Live Show team (@BeepIsTooStrong). Feedback and bug reports are welcome on GitHub Issues or in our Discord.
