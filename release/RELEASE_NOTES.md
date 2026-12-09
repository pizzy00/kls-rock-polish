TimeLight Rock & Boulder Polish 1.0.2 for **stock Kenshi (Ogre 1.8) and MeitouClient (0.24.x through 0.27.x)**: fixes 40 textureless small and medium boulders with welded smooth normals, clean cylindrical-plus-cap UVs at ~1.01x vanilla triangle count, and 84 non-striped single-stone `UV_MAPPED` materials with full tangent-space normal maps.

![TimeLight Rock & Boulder Polish Before and After](https://raw.githubusercontent.com/pizzy00/kls-rock-polish/main/docs/kls_rock_polish_hero.jpg)

### What's New in 1.0.2 (Biome Blending & Brightness Polish)
- **No More Sticking-Out White Rocks (Hiver Villages / Vain / Grass):** Fixed `FOLIAGE_Bouldersmall-white-inGrass01 (Brown - sub rocks)` to use warm earthy stone (`Landtexture_Rocksurface01_DIF`), toned down `white-inGrass02..04` from bright chalky `Whitestone_Floor` to muted weathered grey `ScarredRock_DIF` + `PlainSandstoneLoop_NML`, and moved `Rock_FlatSlab01..06` from bright light-grey to warm earthy `Landtexture_Rocksurface01_DIF` + `Bedded_Sandstone_NML`.
- **Brighter Non-Striped Dark Desert Boulders (Squin / Stenn Desert / Dunes):** Shifted dark small boulders and dune boulders (`ContourStones`, `Bouldersmall15..21`, `AkakusDark`, `ManyDark Small DUNES`, `DUNE_Boulder01..17`) to brighter warm weathered stone (`Road_NewTex_Stones02_DIF` + `ScarredRock_NML`) with zero horizontal or vertical dark grid lines.
- **Same ~1.01x Vanilla Poly Count (`3,112 -> 3,140` tris):** 39 of 40 rock meshes stay at exact 1.0x vanilla triangle count with welded smooth normals and clean UVs; only the 10-tri `Bouldersmall15` is subdivided once to 40 tris. Drop-in save-compatible update (`KlsRockPolish.mod`).

### Install
1. Download **TimeLightRockPolish-1.0.2.zip** below.
2. Extract the `KlsRockPolish` folder into your Kenshi `mods` directory (`mods/KlsRockPolish/KlsRockPolish.mod`).
3. Enable **TimeLight Rock & Boulder Polish** in the Kenshi or MeitouClient launcher.

### Beta / Work in Progress & AI Disclosure
- **Beta / WIP:** This mod is an active work in progress and there may be bugs. Please report any bugs or biome blending feedback in the official MeitouClient Modding Discord: https://discord.gg/uz6HxCxSWx
- **AI Disclosure:** Built with AI-assisted coding and tooling. Full generator source code is open and public on GitHub under GPL-3.0-or-later.

SHA-256:
- `TimeLightRockPolish-1.0.2.zip`: `948282f57a3cc25c677d3b5ac50ff56258c1b1b3246b8f95499f3ea34e09e6ba`
- `TimeLightRockPolish-1.0.2-source.zip`: `a90f480b4612c8691b1222384e1faecda83e77d100b1efa106cb05e6502da210`
- `KlsRockPolish/KlsRockPolish.mod`: `4fd5c6f488509f558421f10edf138ee7c476ffc2e71a749ab3776891754bf391`
