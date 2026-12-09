KLS Rock & Boulder Polish 1.0.0 for **stock Kenshi (Ogre 1.8) and MeitouClient (0.24.x through 0.27.x)**: replaces 40 ultra-low-poly, textureless small and medium boulder meshes with sculpted, UV-unwrapped rock geometry and converts 84 `TERRAIN` and `TRIPLANAR` `FoliageMesh` records to clean single-stone `UV_MAPPED` materials with full tangent-space normal maps.

![KLS Rock & Boulder Polish Before and After](https://raw.githubusercontent.com/pizzy00/kls-rock-polish/main/docs/kls_rock_polish_hero.jpg)

### Highlights
- **40 Sculpted Rock Meshes (`3,112 -> 25,676` tris):** Upgrades `Bouldersmall15/18/19/20/21`, `Boulder01..07/11/12/14/16/17`, `Boulderbig08/09/10/13`, `FlatSlab01..06`, `SmoothBoulder01..06`, `GreenGlass01..05`, `Rock_LowPoly`, and `Rock_Round` with shape-matched geological sculpting and original bounds preserved.
- **Shape-Following Cylindrical + Flat-Cap UVs:** Eliminates harsh box-cut seams and pole pinching so rock grain and bedding lines wrap naturally around every boulder with smooth normals, tangents, and binormals.
- **84 Clean Material Overrides (`KlsRockPolish.mod`):** Replaces macro-stretched `TERRAIN` (1 tile per 1,667 units) and `TRIPLANAR` (no normal maps in Meitou) small boulders with calm `0.72` to `0.95` tiling and clean single-stone vanilla diffuse + normal maps.
- **Zero Extra Texture VRAM & Zero Conflicts:** Reuses vanilla Kenshi textures (automatically benefits from hi-res packs like `KlsHiResTextures`), ~1.18 MB total, verified `40/40` meshes and `84/84` records in MeitouClient 0.26.2 with 0 overlaps across a 112-mod load order.

### Install
1. Download **KlsRockPolish-1.0.0.zip** below.
2. Extract the `KlsRockPolish` folder into your Kenshi `mods` directory (`mods/KlsRockPolish/KlsRockPolish.mod`).
3. Enable **KLS Textureless Rock & Boulder Polish** in the Kenshi or MeitouClient launcher.

SHA-256:
- `KlsRockPolish-1.0.0.zip`: `d5d77d714ed22e33734caa2606a036d9e6ce0ae47f7b7300c4f9dd9ab1a644a0`
- `KlsRockPolish-1.0.0-source.zip`: `798a1ca20f2174a98390edce0eb47d9d2903bcffc65fda2126d507dd8b2049f6`
- `KlsRockPolish/KlsRockPolish.mod`: `899f5544fe80a546bb008e600f3c156972a7536a725546170614009e283be3e6`
