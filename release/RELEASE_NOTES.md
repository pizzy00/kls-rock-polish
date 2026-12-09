TimeLight Rock & Boulder Polish 1.0.1 for **stock Kenshi (Ogre 1.8) and MeitouClient (0.24.x through 0.27.x)**: fixes 40 textureless small and medium boulders with welded smooth normals, clean cylindrical-plus-cap UVs at ~1.01x vanilla triangle count, and 84 non-striped single-stone `UV_MAPPED` materials with full tangent-space normal maps.

![TimeLight Rock & Boulder Polish Before and After](https://raw.githubusercontent.com/pizzy00/kls-rock-polish/main/docs/kls_rock_polish_hero.jpg)

### What's New in 1.0.1 (Community Feedback Update)
- **8x Lower Poly Count (`25,676 -> 3,140` total tris, ~1.01x vanilla):** 39 of 40 meshes now keep their exact 1.0x vanilla triangle count using welded smooth vertex normals and tangent-space normal maps; only the 10-triangle `Bouldersmall15` is subdivided once (`10 -> 40` tris, down from 640 tris). Zip size dropped from 899 KB to ~195 KB.
- **No More Striped Dry-Mud Look on Dark Boulders:** Replaced the striped `Akakus_Purple_Rocks`, `Akakus_NewRockFaces`, and `WavySedimentaryDARK` textures on dark small boulders and dune rocks (`ContourStones`, `Bouldersmall15..21`, `AkakusDark`, `ManyDark Small DUNES`, `DUNE_Boulder01..17`) with non-striped `Darkstone_Floor_DIF` and `SeaCliff_MeltLoop_DIF` paired with `ScarredRock_NML`.
- **Save-Compatible Update:** Keeps the `KlsRockPolish` folder and `KlsRockPolish.mod` filename unchanged for drop-in replacement on existing saves.

### Install
1. Download **TimeLightRockPolish-1.0.1.zip** below.
2. Extract the `KlsRockPolish` folder into your Kenshi `mods` directory (`mods/KlsRockPolish/KlsRockPolish.mod`).
3. Enable **TimeLight Rock & Boulder Polish** in the Kenshi or MeitouClient launcher.

SHA-256:
- `TimeLightRockPolish-1.0.1.zip`: `d9f70289b38917db6afd1558fbc9c6b824ab01a0f90943e24cc94e1682041874`
- `TimeLightRockPolish-1.0.1-source.zip`: `820e738fe3e031687c30492ecf44c0486181e2a882b5d84b3f2309be439dc246`
- `KlsRockPolish/KlsRockPolish.mod`: `0e3bc284a093f63309302f887f76b4f66361270c44b0fb40bafc5bb7cbbad1be`
