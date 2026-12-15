# Changelog

## 1.0.3 (2026-12-14)
- **Fixed flat diffuse appearance on dark/contour/dune small boulders in shade, fog, and night light:** Replaced nearly flat `Road_NewTex_Stones02_DIF.dds` (`std = 6.6`) on dark small boulders, `ContourStones`, and `DUNE_Boulder` records with real-grain, non-striped `ScarredRock_DIF.dds` (`std = 24.5`) paired with `ScarredRock_NML.dds` (`tile = 0.90`).
- **Verified on MeitouClient 0.29.0:** Confirmed `40/40` meshes and `84/84` `FoliageMesh` overrides resolve cleanly through MeitouClient 0.29.0's `AssetLocator`, `GameDatabase`, and `FoliageWorld` with 0 conflicts.

## 1.0.2 (2026-12-09)
- **Fixed bright white rocks sticking out in grassy and Hive biomes:** Fixed `FOLIAGE_Bouldersmall-white-inGrass01 (Brown - sub rocks)` to use warm earthy stone (`Landtexture_Rocksurface01_DIF`) instead of white, toned down `FOLIAGE_Bouldersmall-white-inGrass02..04` from bright `Whitestone_Floor` to muted weathered grey `ScarredRock_DIF` + `PlainSandstoneLoop_NML`, and shifted `Rock_FlatSlab01..06` from bright light-grey `Bedded_Sandstone_DIF` to warm earthy `Landtexture_Rocksurface01_DIF` + `Bedded_Sandstone_NML`.
- **Brighter, non-striped dark desert boulders (Squin / Stenn Desert / Dunes):** Shifted dark small boulders and dune boulders (`ContourStones`, `Bouldersmall15..21`, `AkakusDark`, `ManyDark Small DUNES`, `DUNE_Boulder01..17`) to brighter warm weathered stone (`Road_NewTex_Stones02_DIF` + `ScarredRock_NML`) with zero dark grid lines so they blend naturally on pale desert sand.

## 1.0.1 (2026-12-09)
- **Community feedback: massive poly-count reduction (`25,676 -> 3,140` total tris, ~1.01x vanilla):** Replaced heavy subdivision with welded smooth vertex normals and clean UV/tangent generation at 1.0x vanilla triangle count on 39 of 40 rock meshes, subdividing only the 10-tri `Bouldersmall15` once (`10 -> 40` tris, down from 640 tris).
- **Community feedback: removed striped dry-mud look on dark boulders:** Replaced striped `Akakus_Purple_Rocks_DIF`, `Akakus_NewRockFaces_DIF`, and `WavySedimentaryDARK_DIF` on dark boulders (`ContourStones`, `Bouldersmall15..21`, `BouldersmallAkakusDark`, `ManyDark Small DUNES`, `DUNE_Boulder01..17`) with non-striped `Darkstone_Floor_DIF` and `SeaCliff_MeltLoop_DIF` paired with `ScarredRock_NML`.
- **TimeLight branding:** Updated public display title to **TimeLight Rock & Boulder Polish** while keeping internal folder `KlsRockPolish` and `KlsRockPolish.mod` unchanged for full save compatibility.

## 1.0.0 (2026-12-08)
- Initial public release for stock Kenshi (Ogre 1.8) and MeitouClient (0.24.x through 0.27.x).
- Upgraded 40 low-poly small and medium boulder meshes and converted 84 `TERRAIN` and `TRIPLANAR` `FoliageMesh` records in `KlsRockPolish.mod` (FCS v16) to `UV_MAPPED` with clean single-stone vanilla diffuse + normal maps.
