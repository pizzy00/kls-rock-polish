# Changelog

## 1.0.1 (2026-12-09)
- **Community feedback: massive poly-count reduction (`25,676 -> 3,140` total tris, ~1.01x vanilla):** Replaced heavy subdivision with welded smooth vertex normals and clean UV/tangent generation at 1.0x vanilla triangle count on 39 of 40 rock meshes, subdividing only the 10-tri `Bouldersmall15` once (`10 -> 40` tris, down from 640 tris).
- **Community feedback: removed striped dry-mud look on dark boulders:** Replaced striped `Akakus_Purple_Rocks_DIF`, `Akakus_NewRockFaces_DIF`, and `WavySedimentaryDARK_DIF` on dark boulders (`ContourStones`, `Bouldersmall15..21`, `BouldersmallAkakusDark`, `ManyDark Small DUNES`, `DUNE_Boulder01..17`) with non-striped `Darkstone_Floor_DIF` and `SeaCliff_MeltLoop_DIF` paired with `ScarredRock_NML`.
- **TimeLight branding:** Updated public display title to **TimeLight Rock & Boulder Polish** while keeping internal folder `KlsRockPolish` and `KlsRockPolish.mod` unchanged for full save compatibility.

## 1.0.0 (2026-12-08)
- Initial public release for stock Kenshi (Ogre 1.8) and MeitouClient (0.24.x through 0.27.x).
- Upgraded 40 low-poly small and medium boulder meshes and converted 84 `TERRAIN` and `TRIPLANAR` `FoliageMesh` records in `KlsRockPolish.mod` (FCS v16) to `UV_MAPPED` with clean single-stone vanilla diffuse + normal maps.
