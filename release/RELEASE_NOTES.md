TimeLight Rock & Boulder Polish 1.0.3 for **stock Kenshi (Ogre 1.8) and MeitouClient (0.24.x through 0.29.x)**: fixes 40 textureless small and medium boulders with welded smooth normals, clean cylindrical-plus-cap UVs at ~1.01x vanilla triangle count, and 84 non-striped single-stone `UV_MAPPED` materials with full tangent-space normal maps.

![TimeLight Rock & Boulder Polish Before and After](https://raw.githubusercontent.com/pizzy00/kls-rock-polish/main/docs/kls_rock_polish_hero.jpg)

### What's New in 1.0.3 (Diffuse Grain Visibility Fix & Meitou 0.29.0 Verified)
- **Replaced flat diffuse on dark/contour/dune small boulders:** Swapped nearly flat `Road_NewTex_Stones02_DIF.dds` (`std = 6.6`) on dark small boulders, `ContourStones`, and `DUNE_Boulder` records to real-grain, non-striped `ScarredRock_DIF.dds` (`std = 24.5`) + `ScarredRock_NML.dds` (`tile = 0.90`) so rock texture stays clearly visible in shade, fog, night lighting, and gameplay camera distances.
- **Verified on MeitouClient 0.29.0:** Confirmed all `40/40` meshes and `84/84` `FoliageMesh` overrides load cleanly through MeitouClient 0.29.0 with 0 conflicts across a 126-mod load order.
- **Same ~1.01x Vanilla Poly Count (`3,112 -> 3,140` tris):** 39 of 40 rock meshes stay at exact 1.0x vanilla triangle count with welded smooth normals and clean UVs; only the 10-tri `Bouldersmall15` is subdivided once to 40 tris. Drop-in save-compatible update (`KlsRockPolish.mod`).

### Install
1. Download **TimeLightRockPolish-1.0.3.zip** below (or subscribe on [Steam Workshop](https://steamcommunity.com/sharedfiles/filedetails/?id=3853244974)).
2. Extract the `KlsRockPolish` folder into your Kenshi `mods` directory (`mods/KlsRockPolish/KlsRockPolish.mod`).
3. Enable **TimeLight Rock & Boulder Polish** in the Kenshi or MeitouClient launcher.

### Beta / Work in Progress & AI Disclosure
- **Beta / WIP:** This mod is an active work in progress and there may be bugs. Please report any bugs or biome blending feedback in the official MeitouClient Modding Discord: https://discord.gg/uz6HxCxSWx
- **AI Disclosure:** Built with AI-assisted coding and tooling. Full generator source code is open and public on GitHub under GPL-3.0-or-later.

SHA-256:
- `TimeLightRockPolish-1.0.3.zip`: `6deafe84f292540f4a4772c4f567eaf198082691d14a3a6a3f31030453da2749`
- `TimeLightRockPolish-1.0.3-source.zip`: `9ced22b0613ffdf8012d07b5974495de0ae2d037541ddb8bd9fae1b1c7a147a0`
- `KlsRockPolish/KlsRockPolish.mod`: `364e41e3894874c8a5533f60f528f3fdf63ee225fde8d74a22bbcc893d905c48`
