# Changelog

## 1.0.0 (2026-12-08)
- Initial public release for stock Kenshi (Ogre 1.8) and MeitouClient (0.24.x through 0.27.x).
- Upgraded 40 low-poly small and medium boulder meshes (`3,112 -> 25,676` total tris) with shape-matched geological sculpting, continuous cylindrical-side plus planar cap UVs, smooth normals, and Lengyel tangents/binormals.
- Converted 84 `TERRAIN` and `TRIPLANAR` small/medium boulder `FoliageMesh` records in `KlsRockPolish.mod` (FCS v16) to `UV_MAPPED` with calm `0.72` to `0.95` tiling and clean single-stone vanilla diffuse + normal maps.
- Verified `40/40` meshes and `84/84` FCS overrides with MeitouClient 0.26.2 (`OgreMeshReader`, `FcsReader`, `GameDatabase`, `FoliageWorld`) and 0 conflicts across a 112-mod load order.
