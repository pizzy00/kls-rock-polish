"""build_rock_polish.py: Builds the KlsRockPolish Kenshi mod (works in both vanilla Kenshi and Meitou).

Root cause fixed:
1. Small & medium boulders across 37-45 biomes use material type 2 (TERRAIN) or 1/5 (TRIPLANAR)
   with macro tiling (1 texture repeat per 100-1,667 world units), stretching ~6-40 texels across
   an entire boulder (making them look completely textureless), and in Meitou triplanar foliage
   skips tangent-space normal maps entirely.
2. Many small boulders (Bouldersmall15..21, Boulder01..17, FlatSlab01..06, SmoothBoulder01..06)
   are ultra-low-poly 10-to-52 triangle blocks, several with no UVs at all.

What this generator produces in out/KlsRockPolish/:
- 40 shape-matched, subtly sculpted Ogre 1.8 .mesh files with continuous cylindrical-side +
  top/bottom cap UVs (eliminating harsh 45-degree box-cut seams and preserving natural strata flow),
  smooth normals, and Gram-Schmidt tangents & binormals matching original bounds and origins.
- KlsRockPolish.mod (FCS v16) switching 84 affected small/medium rock FoliageMesh records to
  material type 0 (UV_MAPPED) with calm, natural ~0.7x-1.0x rock grain scale and shape-matched
  single-stone diffuse + normal maps (100% vanilla-compatible, zero external mod dependencies).
"""

from __future__ import annotations

import hashlib
import math
import os
import shutil
import struct
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, r"C:\Users\PatrickMcKee\Documents\Dev-Fun\kls-asset-re-kit\mod_tools")
import kenshi_mod_inspector as K

DATA = Path(r"G:\SteamLibrary\steamapps\common\Kenshi\data")
OUT_MOD = Path(r"C:\Users\PatrickMcKee\Documents\Dev-Fun\kls-rock-polish\out\KlsRockPolish")

# Low-poly friendly recipes for all 40 textureless small & medium rock meshes.
# 39 of 40 meshes stay at 1.0x vanilla triangle count (0 subdivisions) with welded smooth normals,
# clean cylindrical+cap UVs, and full Lengyel tangents/binormals. Only the 10-tri Bouldersmall15
# gets 1 subdivision (10 -> 40 tris, matching Bouldersmall18..21) so total poly count stays ~1.01x vanilla.
# (mesh_filename -> (subdiv_rounds, smooth_iters, smooth_lambda, crag_amp, strata_amp, flat_top))
MESH_RECIPES: dict[str, tuple[int, int, float, float, float, bool]] = {
    # Small fieldstones / contour stones (40-48 tris)
    "Bouldersmall15.mesh": (1, 1, 0.26, 0.015, 0.000, False),  # 10 -> 40 tris (4x)
    "Bouldersmall18.mesh": (0, 0, 0.00, 0.000, 0.000, False),  # 42 tris (1x)
    "Bouldersmall19.mesh": (0, 0, 0.00, 0.000, 0.000, False),  # 46 tris (1x)
    "Bouldersmall20.mesh": (0, 0, 0.00, 0.000, 0.000, False),  # 48 tris (1x)
    "Bouldersmall21.mesh": (0, 0, 0.00, 0.000, 0.000, False),  # 48 tris (1x)
    # Standard boulders used in 37 biomes (38-48 tris, 1x vanilla)
    "Boulder01.mesh": (0, 0, 0.00, 0.000, 0.000, False),
    "Boulder02.mesh": (0, 0, 0.00, 0.000, 0.000, False),
    "Boulder03.mesh": (0, 0, 0.00, 0.000, 0.000, False),
    "Boulder04.mesh": (0, 0, 0.00, 0.000, 0.000, False),
    "Boulder05.mesh": (0, 0, 0.00, 0.000, 0.000, False),
    "Boulder06.mesh": (0, 0, 0.00, 0.000, 0.000, False),
    "Boulder07.mesh": (0, 0, 0.00, 0.000, 0.000, False),
    "Boulder11.mesh": (0, 0, 0.00, 0.000, 0.000, False),
    "Boulder12.mesh": (0, 0, 0.00, 0.000, 0.000, False),
    "Boulder14.mesh": (0, 0, 0.00, 0.000, 0.000, False),
    "Boulder16.mesh": (0, 0, 0.00, 0.000, 0.000, False),
    "Boulder17.mesh": (0, 0, 0.00, 0.000, 0.000, False),
    # Larger medium boulders used in 26 biomes (112-196 tris, 1x vanilla)
    "Boulderbig08.mesh": (0, 0, 0.00, 0.000, 0.000, False),
    "Boulderbig09.mesh": (0, 0, 0.00, 0.000, 0.000, False),
    "Boulderbig10.mesh": (0, 0, 0.00, 0.000, 0.000, False),
    "Boulderbig13.mesh": (0, 0, 0.00, 0.000, 0.000, False),
    # Flat slabs used in 9 biomes (32-52 tris, 1x vanilla + clean UVs)
    "FlatSlab01.mesh": (0, 0, 0.00, 0.000, 0.000, True),
    "FlatSlab02.mesh": (0, 0, 0.00, 0.000, 0.000, True),
    "FlatSlab03.mesh": (0, 0, 0.00, 0.000, 0.000, True),
    "FlatSlab04.mesh": (0, 0, 0.00, 0.000, 0.000, True),
    "FlatSlab05.mesh": (0, 0, 0.00, 0.000, 0.000, True),
    "FlatSlab06.mesh": (0, 0, 0.00, 0.000, 0.000, True),
    # Smooth boulders in ForestLand (96-162 tris, 1x vanilla + gentle smooth + clean UVs)
    "SmoothBoulder01.mesh": (0, 1, 0.22, 0.000, 0.000, False),
    "SmoothBoulder02.mesh": (0, 1, 0.22, 0.000, 0.000, False),
    "SmoothBoulder03.mesh": (0, 1, 0.22, 0.000, 0.000, False),
    "SmoothBoulder04.mesh": (0, 1, 0.22, 0.000, 0.000, False),
    "SmoothBoulder05.mesh": (0, 1, 0.22, 0.000, 0.000, False),
    "SmoothBoulder06.mesh": (0, 1, 0.22, 0.000, 0.000, False),
    # GreenGlass shards (35-95 tris, 1x vanilla + clean UVs)
    "GreenGlass01.mesh": (0, 0, 0.00, 0.000, 0.000, False),
    "GreenGlass02.mesh": (0, 0, 0.00, 0.000, 0.000, False),
    "GreenGlass03.mesh": (0, 0, 0.00, 0.000, 0.000, False),
    "GreenGlass04.mesh": (0, 0, 0.00, 0.000, 0.000, False),
    "GreenGlass05.mesh": (0, 0, 0.00, 0.000, 0.000, False),
    # Legacy foliage/rocks (90 tris, 1x vanilla + clean UVs)
    "Rock_LowPoly.mesh": (0, 0, 0.00, 0.000, 0.000, False),
    "Rock_Round.mesh": (0, 1, 0.20, 0.000, 0.000, False),
}

# Clean, calm single-stone vanilla Kenshi textures (no striped mud-crack or cobble-pile patterns)
TEX_ROOT = r".\data\newland\land\textures"
EARTH_ROCK_DIF = TEX_ROOT + r"\Landtexture_Rocksurface01_DIF.dds"
DARKSTONE_DIF = TEX_ROOT + r"\Darkstone_Floor_DIF.dds"
BASALT_DARK_DIF = TEX_ROOT + r"\SeaCliff_MeltLoop_DIF.dds"
SCARRED_ROCK_DIF = TEX_ROOT + r"\ScarredRock_DIF.dds"
SCARRED_ROCK_NML = TEX_ROOT + r"\ScarredRock_NML.dds"
SANDSTONE_CLEAN_NML = TEX_ROOT + r"\PlainSandstoneLoop_NML.dds"
SANDSTONE_CLEAN_DIF = TEX_ROOT + r"\PlainSandstoneLoop_DIF.dds"
WHITESTONE_DIF = TEX_ROOT + r"\Whitestone_Floor_DIF.dds"
WHITESTONE_NML = TEX_ROOT + r"\Whitestone_Floor_NML.dds"
SWAMP_ROCK_DIF = TEX_ROOT + r"\Landtexture_Swamp_Rocksurface01_DIF.dds"
BEDDED_SLAB_DIF = TEX_ROOT + r"\Bedded_Sandstone_DIF.dds"
BEDDED_SLAB_NML = TEX_ROOT + r"\Bedded_Sandstone_NML.dds"


# ---------------------------------------------------------------------------
# Ogre 1.8 .mesh reader (positions + faces + material name)
# ---------------------------------------------------------------------------

def read_ogre_mesh(path: Path) -> tuple[str, np.ndarray, np.ndarray]:
    """Return (material_name, verts_f32 [N,3], faces_u32 [M,3])."""
    raw = path.read_bytes()
    if len(raw) < 16 or struct.unpack_from("<H", raw, 0)[0] != 0x1000:
        raise ValueError(f"Not an Ogre mesh: {path}")
    pos = raw.find(b"\n", 2) + 1

    mat_name = "01-Default"
    all_v = []
    all_f = []
    v_off = 0

    while pos + 6 <= len(raw):
        cid, clen = struct.unpack_from("<HI", raw, pos)
        if clen < 6:
            break
        cend = min(len(raw), pos + clen)
        if cid == 0x3000:
            q = pos + 7  # skip skeletallyAnimated
            while q + 6 <= cend:
                scid, sclen = struct.unpack_from("<HI", raw, q)
                if sclen < 6:
                    break
                scend = min(cend, q + sclen)
                if scid == 0x4000:
                    sp = q + 6
                    me = raw.find(b"\n", sp)
                    mat_name = raw[sp:me].decode("latin1", errors="replace")
                    sp = me + 1
                    use_shared = raw[sp] != 0
                    sp += 1
                    ic = struct.unpack_from("<I", raw, sp)[0]
                    sp += 4
                    i32 = raw[sp] != 0
                    sp += 1
                    idx = np.frombuffer(raw, dtype="<u4" if i32 else "<u2", count=ic, offset=sp).astype(np.int32).reshape(-1, 3)
                    sp += ic * (4 if i32 else 2)
                    if not use_shared:
                        gcid, gclen = struct.unpack_from("<HI", raw, sp)
                        if gcid == 0x5000:
                            vc = struct.unpack_from("<I", raw, sp + 6)[0]
                            gp = sp + 10
                            gend = min(len(raw), sp + gclen)
                            elems, bufs = [], {}
                            while gp + 6 <= gend:
                                dcid, dclen = struct.unpack_from("<HI", raw, gp)
                                if dclen < 6:
                                    break
                                if dcid == 0x5100:
                                    ep = gp + 6
                                    eend = min(gend, gp + dclen)
                                    while ep + 6 <= eend:
                                        ecid, eclen = struct.unpack_from("<HI", raw, ep)
                                        if ecid == 0x5110:
                                            elems.append(struct.unpack_from("<HHHHH", raw, ep + 6))
                                        ep += eclen
                                elif dcid == 0x5200:
                                    bidx, vsize = struct.unpack_from("<HH", raw, gp + 6)
                                    dp = gp + 10
                                    if dp + 6 <= min(gend, gp + dclen):
                                        dcid2, _ = struct.unpack_from("<HI", raw, dp)
                                        if dcid2 == 0x5210:
                                            bufs[bidx] = (vsize, dp + 6)
                                gp += dclen
                            pos_el = next((e for e in elems if e[2] == 1 and e[1] == 2), None)
                            if pos_el and pos_el[0] in bufs and vc > 0:
                                vs, off = bufs[pos_el[0]]
                                arr = np.frombuffer(raw, dtype=np.uint8, count=vc * vs, offset=off).reshape(vc, vs)
                                pts = np.frombuffer(arr[:, pos_el[3] : pos_el[3] + 12].copy(), dtype="<f4").reshape(vc, 3)
                                all_v.append(pts)
                                all_f.append(idx + v_off)
                                v_off += vc
                q = scend
        pos = cend

    if not all_v:
        raise ValueError(f"No geometry decoded from {path}")
    return mat_name, np.vstack(all_v).astype(np.float64), np.vstack(all_f).astype(np.int32)


# ---------------------------------------------------------------------------
# Deterministic 3D low-frequency geological noise + restrained rock sculpting
# ---------------------------------------------------------------------------

def _hash3(ix: np.ndarray, iy: np.ndarray, iz: np.ndarray, seed: int) -> np.ndarray:
    h = (ix * 374761393 + iy * 668265263 + iz * 2147483647 + seed * 1597334677) & 0xFFFFFFFF
    h = ((h ^ (h >> 13)) * 1274126177) & 0xFFFFFFFF
    h = h ^ (h >> 16)
    return (h.astype(np.float64) / 4294967295.0) * 2.0 - 1.0


def value_noise3(pts: np.ndarray, seed: int) -> np.ndarray:
    p0 = np.floor(pts).astype(np.int64)
    f = pts - p0
    u = f * f * (3.0 - 2.0 * f)
    ix, iy, iz = p0[:, 0], p0[:, 1], p0[:, 2]
    c000 = _hash3(ix, iy, iz, seed)
    c100 = _hash3(ix + 1, iy, iz, seed)
    c010 = _hash3(ix, iy + 1, iz, seed)
    c110 = _hash3(ix + 1, iy + 1, iz, seed)
    c001 = _hash3(ix, iy, iz + 1, seed)
    c101 = _hash3(ix + 1, iy, iz + 1, seed)
    c011 = _hash3(ix, iy + 1, iz + 1, seed)
    c111 = _hash3(ix + 1, iy + 1, iz + 1, seed)
    c00 = c000 * (1.0 - u[:, 0]) + c100 * u[:, 0]
    c10 = c010 * (1.0 - u[:, 0]) + c110 * u[:, 0]
    c01 = c001 * (1.0 - u[:, 0]) + c101 * u[:, 0]
    c11 = c011 * (1.0 - u[:, 0]) + c111 * u[:, 0]
    c0 = c00 * (1.0 - u[:, 1]) + c10 * u[:, 1]
    c1 = c01 * (1.0 - u[:, 1]) + c11 * u[:, 1]
    return c0 * (1.0 - u[:, 2]) + c1 * u[:, 2]


def rock_fbm(pts: np.ndarray, seed: int) -> np.ndarray:
    """Broad two-octave geological rock planes (no high-frequency lumpy potato noise)."""
    n1 = value_noise3(pts * 1.15, seed)
    n2 = 1.0 - np.abs(value_noise3(pts * 2.15 + 11.3, seed + 17)) * 2.0  # broad angular stone bevels
    return 0.62 * n1 + 0.38 * n2


def weld_mesh(verts: np.ndarray, faces: np.ndarray, tol: float = 1e-4) -> tuple[np.ndarray, np.ndarray]:
    """Weld duplicate vertices by quantized position and drop degenerate faces."""
    q = np.round(verts / tol).astype(np.int64)
    _, uniq_idx, inv = np.unique(q, axis=0, return_index=True, return_inverse=True)
    new_v = np.zeros((len(uniq_idx), 3), dtype=np.float64)
    counts = np.zeros(len(uniq_idx), dtype=np.int64)
    np.add.at(new_v, inv, verts)
    np.add.at(counts, inv, 1)
    new_v /= counts[:, None]
    new_f = inv[faces]
    valid = (new_f[:, 0] != new_f[:, 1]) & (new_f[:, 1] != new_f[:, 2]) & (new_f[:, 2] != new_f[:, 0])
    return new_v, new_f[valid]


def subdivide_midpoint(verts: np.ndarray, faces: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """1-to-4 midpoint triangle subdivision preserving exact orientation."""
    edge_mid: dict[tuple[int, int], int] = {}
    new_verts = list(verts)
    new_faces = []

    def get_mid(a: int, b: int) -> int:
        key = (a, b) if a < b else (b, a)
        idx = edge_mid.get(key)
        if idx is None:
            idx = len(new_verts)
            new_verts.append(0.5 * (verts[a] + verts[b]))
            edge_mid[key] = idx
        return idx

    for a, b, c in faces:
        a, b, c = int(a), int(b), int(c)
        ab = get_mid(a, b)
        bc = get_mid(b, c)
        ca = get_mid(c, a)
        new_faces.append((a, ab, ca))
        new_faces.append((ab, b, bc))
        new_faces.append((ca, bc, c))
        new_faces.append((ab, bc, ca))

    return np.asarray(new_verts, dtype=np.float64), np.asarray(new_faces, dtype=np.int32)


def compute_smooth_normals(verts: np.ndarray, faces: np.ndarray) -> np.ndarray:
    v0, v1, v2 = verts[faces[:, 0]], verts[faces[:, 1]], verts[faces[:, 2]]
    fn = np.cross(v1 - v0, v2 - v0)
    vn = np.zeros_like(verts)
    np.add.at(vn, faces[:, 0], fn)
    np.add.at(vn, faces[:, 1], fn)
    np.add.at(vn, faces[:, 2], fn)
    ln = np.linalg.norm(vn, axis=1, keepdims=True)
    return np.where(ln > 1e-8, vn / np.maximum(ln, 1e-8), np.array([0.0, 1.0, 0.0]))


def taubin_smooth(verts: np.ndarray, faces: np.ndarray, iters: int, lam: float) -> np.ndarray:
    """Volume-preserving Taubin smoothing (rounds harsh low-poly edges without shrinking)."""
    if iters <= 0 or lam <= 0.0:
        return verts
    n = len(verts)
    adj: list[set[int]] = [set() for _ in range(n)]
    for a, b, c in faces:
        a, b, c = int(a), int(b), int(c)
        adj[a].update((b, c))
        adj[b].update((a, c))
        adj[c].update((a, b))
    v = verts.copy()
    mu = -lam * 1.04
    for _ in range(iters):
        for w in (lam, mu):
            nxt = v.copy()
            for i in range(n):
                nb = adj[i]
                if nb:
                    avg = v[list(nb)].mean(axis=0)
                    nxt[i] = v[i] + w * (avg - v[i])
            v = nxt
    return v


def sculpt_and_unwrap(
    verts: np.ndarray,
    faces: np.ndarray,
    mesh_name: str,
    subdiv_rounds: int,
    smooth_iters: int,
    smooth_lam: float,
    crag_amp: float,
    strata_amp: float,
    flat_top: bool,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Subdivide, sculpt with shape-appropriate broad rock planes, and apply a 3-chart
    geological UV unwrap (continuous 360-degree cylindrical side wrap + planar top & bottom caps).

    Returns (pos[V,3], nrm[V,3], uv[V,2], tan[V,3], bin[V,3], faces[F,3]).
    """
    orig_min = verts.min(axis=0)
    orig_max = verts.max(axis=0)
    orig_ctr = 0.5 * (orig_min + orig_max)
    orig_ext = orig_max - orig_min
    radius = max(1e-3, 0.5 * float(np.linalg.norm(orig_ext)))

    # 1. Weld topology and subdivide
    wv, wf = weld_mesh(verts, faces, tol=max(1e-4, radius * 1e-4))
    for _ in range(subdiv_rounds):
        wv, wf = subdivide_midpoint(wv, wf)

    # 2. Volume-preserving Taubin smoothing to remove harsh low-poly prism creases
    wv = taubin_smooth(wv, wf, smooth_iters, smooth_lam)

    # 3. Restrained deterministic 3D rock sculpting (broad geological faces, no noisy bumps)
    seed = int(hashlib.sha1(mesh_name.lower().encode("utf-8")).hexdigest()[:8], 16)
    vn = compute_smooth_normals(wv, wf)
    norm_p = (wv - orig_ctr) / radius
    crag = rock_fbm(norm_p * 1.35, seed)
    strata = np.sin(norm_p[:, 1] * 6.5 + value_noise3(norm_p * 0.9, seed + 99) * 1.1)
    disp = (crag * crag_amp + strata * strata_amp) * radius
    if flat_top:
        # Keep FlatSlab top/bottom genuinely flat; put subtle strata detail on vertical edges
        side_weight = 1.0 - 0.82 * (vn[:, 1] ** 2)
        disp = disp * side_weight
    disp = np.clip(disp, -0.055 * radius, 0.055 * radius)
    wv = wv + vn * disp[:, None]

    # Re-match original bounding box center & scale slightly so nothing floats or sinks
    new_min = wv.min(axis=0)
    new_max = wv.max(axis=0)
    new_ctr = 0.5 * (new_min + new_max)
    new_ext = np.maximum(new_max - new_min, 1e-4)
    scale_fix = np.clip(orig_ext / new_ext, 0.92, 1.08)
    wv = (wv - new_ctr) * scale_fix + orig_ctr

    # Compute smooth normals on the welded sculpted mesh BEFORE splitting UV seams!
    welded_nrm = compute_smooth_normals(wv, wf)

    # 4. Shape-following 3-chart geological UV unwrap:
    #    - Chart 0 (sides, |ny| < cap_thresh): continuous 360-degree cylindrical wrap around Y
    #      so strata and grain flow continuously around the boulder (only 1 back seam).
    #    - Chart 1 (top cap, ny >= cap_thresh): clean planar (X, Z) projection (no pole pinching).
    #    - Chart 2 (bottom cap, ny <= -cap_thresh, buried in terrain): planar (X, -Z).
    # Calm base UV density: ~0.78 repeats across the rock diameter at tile=(1,1)
    horiz_span = max(1e-3, math.hypot(float(orig_ext[0]), float(orig_ext[2])) * 0.7071)
    avg_span = max(1e-3, float(np.linalg.norm(orig_ext)) * 0.58)
    uv_scale = 0.78 / avg_span
    horiz_radius = max(1e-3, 0.5 * horiz_span)

    # Make cylindrical circumference an exact integer or natural arc-length match so the
    # single back seam lines up seamlessly with tiling textures!
    raw_circ_repeats = (2.0 * math.pi * horiz_radius) * uv_scale
    circ_repeats = max(1.0, round(raw_circ_repeats))
    v_scale = uv_scale

    v0, v1, v2 = wv[wf[:, 0]], wv[wf[:, 1]], wv[wf[:, 2]]
    fn = np.cross(v1 - v0, v2 - v0)
    fn_len = np.maximum(np.linalg.norm(fn, axis=1, keepdims=True), 1e-8)
    fn_u = fn / fn_len

    cap_thresh = 0.50 if flat_top else 0.52
    # Prevent cylindrical pole pinching: any face angled upward/downward OR whose centroid sits
    # near the vertical center axis goes cleanly onto the planar top/bottom cap instead of Chart 0.
    tri_ctr = (v0 + v1 + v2) / 3.0 - orig_ctr
    tri_r = np.hypot(tri_ctr[:, 0], tri_ctr[:, 2])
    near_pole = tri_r < (0.30 * horiz_radius)
    is_top = (fn_u[:, 1] >= cap_thresh) | (near_pole & (fn_u[:, 1] >= 0.0))
    is_bot = (fn_u[:, 1] <= -cap_thresh) | (near_pole & (fn_u[:, 1] < 0.0))
    charts = np.where(is_top, 1, np.where(is_bot, 2, 0))

    # Precompute azimuth angle around Y for cylindrical side faces
    rel_all = wv - orig_ctr
    theta_all = np.arctan2(rel_all[:, 0], rel_all[:, 2])  # [-pi, pi], seam at -Z

    out_pos = []
    out_nrm = []
    out_uv = []
    vmap: dict[tuple[int, int, int], int] = {}
    out_faces = np.empty_like(wf)

    u_off = (seed & 0xFFFF) / 65535.0
    v_off = ((seed >> 16) & 0xFFFF) / 65535.0

    for fi in range(len(wf)):
        ch = int(charts[fi])
        tri = wf[fi]
        if ch == 0:
            thetas = [float(theta_all[int(tri[c])]) for c in range(3)]
            straddles = (max(thetas) - min(thetas)) > math.pi
            for ci in range(3):
                wid = int(tri[ci])
                th = thetas[ci]
                wrap = 1 if (straddles and th < 0.0) else 0
                if wrap:
                    th += 2.0 * math.pi
                key = (wid, 0, wrap)
                oid = vmap.get(key)
                if oid is None:
                    oid = len(out_pos)
                    vmap[key] = oid
                    p = wv[wid]
                    out_pos.append(p)
                    out_nrm.append(welded_nrm[wid])
                    u = ((th + math.pi) / (2.0 * math.pi)) * circ_repeats + u_off
                    v = (-rel_all[wid, 1]) * v_scale + v_off
                    out_uv.append((u, v))
                out_faces[fi, ci] = oid
        else:
            sgn = 1.0 if ch == 1 else -1.0
            for ci in range(3):
                wid = int(tri[ci])
                key = (wid, ch, 0)
                oid = vmap.get(key)
                if oid is None:
                    oid = len(out_pos)
                    vmap[key] = oid
                    p = wv[wid]
                    out_pos.append(p)
                    out_nrm.append(welded_nrm[wid])
                    rel = rel_all[wid]
                    u = rel[0] * uv_scale + u_off
                    v = (sgn * rel[2]) * uv_scale + v_off
                    out_uv.append((u, v))
                out_faces[fi, ci] = oid

    pos_arr = np.asarray(out_pos, dtype=np.float32)
    nrm_arr = np.asarray(out_nrm, dtype=np.float32)
    uv_arr = np.asarray(out_uv, dtype=np.float32)

    # 5. Compute exact per-vertex tangent & binormal via Lengyel's MikkTSpace-compatible formula
    tan_acc = np.zeros_like(pos_arr, dtype=np.float64)
    bin_acc = np.zeros_like(pos_arr, dtype=np.float64)
    p0, p1, p2 = pos_arr[out_faces[:, 0]], pos_arr[out_faces[:, 1]], pos_arr[out_faces[:, 2]]
    t0, t1, t2 = uv_arr[out_faces[:, 0]], uv_arr[out_faces[:, 1]], uv_arr[out_faces[:, 2]]
    e1 = (p1 - p0).astype(np.float64)
    e2 = (p2 - p0).astype(np.float64)
    du1 = (t1 - t0).astype(np.float64)
    du2 = (t2 - t0).astype(np.float64)
    det = du1[:, 0] * du2[:, 1] - du2[:, 0] * du1[:, 1]
    inv_det = np.where(np.abs(det) > 1e-10, 1.0 / np.where(np.abs(det) > 1e-10, det, 1.0), 0.0)
    ft = (e1 * du2[:, 1:2] - e2 * du1[:, 1:2]) * inv_det[:, None]
    fb = (e2 * du1[:, 0:1] - e1 * du2[:, 0:1]) * inv_det[:, None]
    for ci in range(3):
        np.add.at(tan_acc, out_faces[:, ci], ft)
        np.add.at(bin_acc, out_faces[:, ci], fb)

    # Gram-Schmidt orthogonalize tangent & binormal against smooth vertex normal
    n64 = nrm_arr.astype(np.float64)
    n_len = np.linalg.norm(n64, axis=1, keepdims=True)
    n64 = np.where(n_len > 1e-6, n64 / np.maximum(n_len, 1e-6), np.array([0.0, 1.0, 0.0]))
    t_orth = tan_acc - np.sum(tan_acc * n64, axis=1, keepdims=True) * n64
    t_len = np.linalg.norm(t_orth, axis=1, keepdims=True)
    fallback = np.where(np.abs(n64[:, 1:2]) < 0.9, np.array([0.0, 1.0, 0.0]), np.array([1.0, 0.0, 0.0]))
    t_fb = np.cross(fallback, n64)
    t_fb /= np.maximum(np.linalg.norm(t_fb, axis=1, keepdims=True), 1e-8)
    t_unit = np.where(t_len > 1e-6, t_orth / np.maximum(t_len, 1e-6), t_fb)
    b_cross = np.cross(n64, t_unit)
    hand = np.where(np.sum(b_cross * bin_acc, axis=1, keepdims=True) < 0.0, -1.0, 1.0)
    b_unit = b_cross * hand

    return (
        pos_arr,
        n64.astype(np.float32),
        uv_arr,
        t_unit.astype(np.float32),
        b_unit.astype(np.float32),
        out_faces.astype(np.uint32),
    )


# ---------------------------------------------------------------------------
# Ogre 1.8 binary .mesh serializer (100% compatible with Ogre 1.8 & Meitou)
# ---------------------------------------------------------------------------

def _chunk(cid: int, payload: bytes) -> bytes:
    return struct.pack("<HI", cid, 6 + len(payload)) + payload


def write_ogre_mesh(
    path: Path,
    mat_name: str,
    pos: np.ndarray,
    nrm: np.ndarray,
    uv: np.ndarray,
    tan: np.ndarray,
    binorm: np.ndarray,
    faces: np.ndarray,
) -> None:
    vc = len(pos)
    ic = faces.size
    use_32 = vc > 65535

    vbuf = np.empty((vc, 14), dtype="<f4")
    vbuf[:, 0:3] = pos
    vbuf[:, 3:6] = nrm
    vbuf[:, 6:8] = uv
    vbuf[:, 8:11] = tan
    vbuf[:, 11:14] = binorm
    vdata_bytes = vbuf.tobytes()

    decl_payload = b"".join(
        [
            _chunk(0x5110, struct.pack("<HHHHH", 0, 2, 1, 0, 0)),   # POSITION FLOAT3 @ 0
            _chunk(0x5110, struct.pack("<HHHHH", 0, 2, 4, 12, 0)),  # NORMAL FLOAT3 @ 12
            _chunk(0x5110, struct.pack("<HHHHH", 0, 1, 7, 24, 0)),  # TEXCOORD0 FLOAT2 @ 24
            _chunk(0x5110, struct.pack("<HHHHH", 0, 2, 9, 32, 0)),  # TANGENT FLOAT3 @ 32
            _chunk(0x5110, struct.pack("<HHHHH", 0, 2, 8, 44, 0)),  # BINORMAL FLOAT3 @ 44
        ]
    )
    vdecl_chunk = _chunk(0x5100, decl_payload)
    vbuf_data_chunk = _chunk(0x5210, vdata_bytes)
    vbuf_chunk = _chunk(0x5200, struct.pack("<HH", 0, 56) + vbuf_data_chunk)
    geom_chunk = _chunk(0x5000, struct.pack("<I", vc) + vdecl_chunk + vbuf_chunk)

    idx_bytes = faces.astype("<u4" if use_32 else "<u2").tobytes()
    sub_op_chunk = _chunk(0x4010, struct.pack("<H", 4))  # OT_TRIANGLE_LIST
    submesh_payload = (
        mat_name.encode("latin1") + b"\n"
        + struct.pack("<B", 0)
        + struct.pack("<I", ic)
        + struct.pack("<B", 1 if use_32 else 0)
        + idx_bytes
        + geom_chunk
        + sub_op_chunk
    )
    submesh_chunk = _chunk(0x4000, submesh_payload)

    bmin = pos.min(axis=0)
    bmax = pos.max(axis=0)
    radius = float(np.max(np.linalg.norm(pos, axis=1)))
    bounds_chunk = _chunk(
        0x9000,
        struct.pack("<7f", float(bmin[0]), float(bmin[1]), float(bmin[2]), float(bmax[0]), float(bmax[1]), float(bmax[2]), radius),
    )
    name_elem = _chunk(0xA100, struct.pack("<H", 0) + b"SubMesh0\n")
    name_table_chunk = _chunk(0xA000, name_elem)

    mesh_chunk = _chunk(0x3000, struct.pack("<B", 0) + submesh_chunk + bounds_chunk + name_table_chunk)
    header = struct.pack("<H", 0x1000) + b"[MeshSerializer_v1.8]\n"

    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(header + mesh_chunk)


# ---------------------------------------------------------------------------
# FCS v16 .mod reader + writer (overrides ONLY target FoliageMesh material fields)
# ---------------------------------------------------------------------------

def read_base_foliage_meshes() -> dict[str, dict]:
    merged: dict[str, dict] = {}
    for mod in ("gamedata.base", "Newwworld.mod", "rebirth.mod"):
        p = DATA / mod
        if not p.is_file():
            continue
        data = p.read_bytes()
        cur = K._BinaryCursor(data)
        ft = cur.u32()
        cur.u32()
        if ft >= 17:
            cur.u32()
        cur.str(); cur.str(); cur.str(); cur.str()
        if ft >= 17:
            cur.u32(); cur.u32()
            base = cur.pos
            for tl in (1, 2, 0, 4, 5, 8, 9):
                pr = base + tl
                if pr + 8 <= len(data):
                    _, cc = struct.unpack_from("<II", data, pr)
                    if cc <= 2_000_000 and K._plausible_record_start(data, pr + 8, cc):
                        cur.pos = pr
                        break
        cur.u32()
        rc = cur.u32()
        for _ in range(rc):
            if cur.remaining() <= 0:
                break
            cur.u32()
            rtid = cur.u32()
            rid = cur.u32()
            name = cur.str()
            sid = cur.str()
            cur.i32()
            tname = K.record_type_name(rtid)
            rec = {"name": name, "sid": sid, "rid": rid, "ints": {}, "floats": {}, "files": {}}
            for _ in range(cur.u32()):
                cur.str(); cur.u8()
            for _ in range(cur.u32()):
                k = cur.str(); rec["floats"][k] = cur.f32()
            for _ in range(cur.u32()):
                k = cur.str(); rec["ints"][k] = cur.i32()
            for _ in range(cur.u32()):
                cur.str(); cur.skip(12)
            for _ in range(cur.u32()):
                cur.str(); cur.skip(16)
            for _ in range(cur.u32()):
                cur.str(); cur.str()
            for _ in range(cur.u32()):
                k = cur.str(); rec["files"][k] = cur.str()
            for _ in range(cur.u32()):
                cur.str()
                for _ in range(cur.u32()):
                    cur.str(); cur.skip(12)
            for _ in range(cur.u32()):
                cur.str(); cur.str(); cur.skip(28)
                if ft >= 16:
                    for _ in range(cur.u32()):
                        cur.str()
            if tname == "FoliageMesh":
                if sid not in merged:
                    merged[sid] = rec
                else:
                    merged[sid]["ints"].update(rec["ints"])
                    merged[sid]["floats"].update(rec["floats"])
                    merged[sid]["files"].update(rec["files"])
                    if name:
                        merged[sid]["name"] = name
    return merged


def _w_i32(v: int) -> bytes:
    return struct.pack("<i", v)


def _w_u32(v: int) -> bytes:
    return struct.pack("<I", v)


def _w_f32(v: float) -> bytes:
    return struct.pack("<f", v)


def _w_str(s: str) -> bytes:
    b = s.encode("utf-8")
    return _w_i32(len(b)) + b


def choose_clean_material(rec_name: str, mbase: str, cur_tex: str, cur_nml: str) -> tuple[dict[str, str], float, float]:
    """Return (file_overrides, tile_xy, specular_mult) matched to rock shape & biome tone.

    Every selected texture is a clean single-stone surface (no noisy multi-rock cobble/rubble
    patterns or harsh cliff-wall normal maps), and tiling stays calm (~0.70x-1.05x).
    """
    out_files: dict[str, str] = {}
    cur_tex_low = os.path.basename(cur_tex.replace("\\", "/")).lower()
    name_low = rec_name.lower()

    # 1. Smooth water-worn / forest boulders: genuinely smooth mossy stone, calm uniform fine grain
    if mbase.startswith("smoothboulder"):
        out_files["texture map"] = SWAMP_ROCK_DIF
        out_files["normal map"] = SANDSTONE_CLEAN_NML
        return out_files, 0.78, 0.14

    # 2. Flat sedimentary slabs: fine horizontal bedding matching flat slab silhouette
    if mbase.startswith("flatslab"):
        out_files["texture map"] = BEDDED_SLAB_DIF
        out_files["normal map"] = BEDDED_SLAB_NML
        return out_files, 0.72, 0.10

    # 3. Crystalline GreenGlass shards: preserve vanilla GreenGlass diffuse, glossy specular
    if mbase.startswith("greenglass"):
        return out_files, 0.90, 0.65

    # 4. Medium-large boulders (Boulderbig08..13): replace noisy HybridRock01 with calm ScarredRock
    if mbase.startswith("boulderbig"):
        if cur_tex_low in ("", "hybridrock01_dif.dds"):
            out_files["texture map"] = SCARRED_ROCK_DIF
            out_files["normal map"] = SCARRED_ROCK_NML
            return out_files, 0.95, 0.10
        if cur_tex_low == "crossbedded_sandstone_dif.dds":
            out_files["texture map"] = SANDSTONE_CLEAN_DIF
            out_files["normal map"] = SANDSTONE_CLEAN_NML
            return out_files, 0.95, 0.10
        out_files["normal map"] = SCARRED_ROCK_NML
        return out_files, 0.95, 0.10

    # 5. Standard boulders (Boulder01..17, 37 biomes): warm solid wasteland stone
    if mbase.startswith("boulder") and not mbase.startswith("bouldersmall"):
        if not cur_tex_low:
            out_files["texture map"] = EARTH_ROCK_DIF
            out_files["normal map"] = SCARRED_ROCK_NML
            return out_files, 0.88, 0.10
        # DUNE_Boulder: replace striped WavySedimentaryDARK with clean dark basalt stone
        out_files["texture map"] = BASALT_DARK_DIF
        out_files["normal map"] = SCARRED_ROCK_NML
        return out_files, 0.85, 0.10

    # 6. Small fieldstones / contour stones (Bouldersmall15..21)
    if mbase.startswith("bouldersmall"):
        # Pale rocks in grass: replace cracked-mud / gravel-floor textures with clean Whitestone
        if "white-ingrass" in name_low or cur_tex_low in ("driedcracked_dif.dds", "desertfloorrock01_dif.dds"):
            out_files["texture map"] = WHITESTONE_DIF
            out_files["normal map"] = WHITESTONE_NML
            return out_files, 0.80, 0.10
        # Desert / sandstone small boulders: swap harsh diagonal Crossbedded for clean PlainSandstone
        if cur_tex_low == "crossbedded_sandstone_dif.dds":
            out_files["texture map"] = SANDSTONE_CLEAN_DIF
            out_files["normal map"] = SANDSTONE_CLEAN_NML
            return out_files, 0.80, 0.10
        # Very dark dune / AkakusDark stones: non-striped dark volcanic basalt stone
        if "dark" in name_low:
            out_files["texture map"] = BASALT_DARK_DIF
            out_files["normal map"] = SCARRED_ROCK_NML
            return out_files, 0.85, 0.10
        # ContourStones & brown-inGrass: replace striped dry-mud Akakus textures with clean Darkstone
        out_files["texture map"] = DARKSTONE_DIF
        out_files["normal map"] = SCARRED_ROCK_NML
        return out_files, 0.85, 0.10

    # Fallback for any legacy rock mesh
    if not cur_tex_low:
        out_files["texture map"] = EARTH_ROCK_DIF
    out_files["normal map"] = SCARRED_ROCK_NML
    return out_files, 0.85, 0.10


def build_fcs_mod(mod_path: Path, patches: list[dict]) -> None:
    author = "Kenshi Live Show"
    desc = (
        "TimeLight Rock & Boulder Polish: upgrades 40 textureless small and medium boulder meshes "
        "with welded smooth normals and clean cylindrical-plus-cap UVs at ~1.01x vanilla poly count, "
        "and converts 84 TERRAIN and TRIPLANAR FoliageMesh records to non-striped single-stone "
        "UV-mapped materials with balanced tangent-space normal maps."
    )
    deps = "gamedata.base,Newwworld.mod"
    refs = ""

    buf = bytearray()
    buf += _w_i32(16)  # FCS v16
    buf += _w_i32(1)
    buf += _w_str(author)
    buf += _w_str(desc)
    buf += _w_str(deps)
    buf += _w_str(refs)
    buf += _w_u32(0x00020000)
    buf += _w_i32(len(patches))

    for p in patches:
        buf += _w_i32(0)
        buf += _w_i32(60)  # FcsRecordType.FoliageMesh = 60
        buf += _w_i32(p["rid"])
        buf += _w_str(p["name"])
        buf += _w_str(p["sid"])
        buf += _w_u32(0x80000001)

        buf += _w_i32(0)  # bools

        floats = p["floats"]
        buf += _w_i32(len(floats))
        for k, v in floats.items():
            buf += _w_str(k) + _w_f32(v)

        ints = p["ints"]
        buf += _w_i32(len(ints))
        for k, v in ints.items():
            buf += _w_str(k) + _w_i32(v)

        buf += _w_i32(0)  # vec3
        buf += _w_i32(0)  # quat
        buf += _w_i32(0)  # strings

        files = p["files"]
        buf += _w_i32(len(files))
        for k, v in files.items():
            buf += _w_str(k) + _w_str(v)

        buf += _w_i32(0)  # ref groups
        buf += _w_i32(0)  # instances

    mod_path.write_bytes(bytes(buf))


def main():
    t0 = time.time()
    if OUT_MOD.exists():
        shutil.rmtree(OUT_MOD)
    OUT_MOD.mkdir(parents=True, exist_ok=True)

    mesh_map = {p.name.lower(): p for p in DATA.rglob("*.mesh")}
    upgraded_meshes: set[str] = set()

    print("=== Phase 1: Sculpting & shape-unwrapping 40 low-poly rock meshes ===")
    total_orig_tris = 0
    total_new_tris = 0
    for mname, (sub_r, sm_i, sm_l, crag_a, strata_a, flat_top) in sorted(MESH_RECIPES.items()):
        src = mesh_map.get(mname.lower())
        if not src:
            print(f"  [WARN] Missing vanilla mesh: {mname}")
            continue
        mat_name, verts, faces = read_ogre_mesh(src)
        orig_t = len(faces)
        pos, nrm, uv, tan, binorm, out_f = sculpt_and_unwrap(
            verts, faces, mname, sub_r, sm_i, sm_l, crag_a, strata_a, flat_top
        )
        rel = src.relative_to(DATA)
        dst = OUT_MOD / rel
        write_ogre_mesh(dst, mat_name, pos, nrm, uv, tan, binorm, out_f)
        upgraded_meshes.add(mname.lower())
        total_orig_tris += orig_t
        total_new_tris += len(out_f)
        print(f"  {mname:24s} | {orig_t:4d} -> {len(out_f):4d} tris ({len(pos):4d} verts) | {rel}")

    print(f"Upgraded {len(upgraded_meshes)} rock meshes ({total_orig_tris} -> {total_new_tris} total tris).")

    print("\n=== Phase 2: Building KlsRockPolish.mod FCS material overrides ===")
    fms = read_base_foliage_meshes()
    patches = []
    for sid, r in sorted(fms.items(), key=lambda kv: kv[1]["name"]):
        mfile = r["files"].get("mesh", "")
        mbase = os.path.basename(mfile.replace("\\", "/")).lower()
        if mbase not in upgraded_meshes:
            continue
        mode = r["ints"].get("material type", 0)
        if mode not in (1, 2, 5):
            continue

        cur_tex = r["files"].get("texture map", "")
        cur_nml = r["files"].get("normal map", "")
        out_files, tile, spec = choose_clean_material(r["name"], mbase, cur_tex, cur_nml)

        patch = {
            "sid": sid,
            "rid": r["rid"],
            "name": r["name"],
            "ints": {"material type": 0},
            "floats": {
                "tile X": tile,
                "tile Y": tile,
                "specular mult": spec,
            },
            "files": out_files,
        }
        patches.append(patch)
        eff_tex = os.path.basename((out_files.get("texture map") or cur_tex).replace("\\", "/"))
        eff_nml = os.path.basename((out_files.get("normal map") or cur_nml).replace("\\", "/"))
        print(f"  [{mode}->0] {r['name']:36s} | {mbase:20s} | tile={tile:.2f} | dif={eff_tex:34s} | nml={eff_nml}")

    mod_path = OUT_MOD / "KlsRockPolish.mod"
    build_fcs_mod(mod_path, patches)

    info_xml = (
        '<?xml version="1.0" encoding="utf-8"?>\n'
        '<ModData xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xmlns:xsd="http://www.w3.org/2001/XMLSchema">\n'
        '  <id>0</id>\n'
        '  <mod>KlsRockPolish</mod>\n'
        '  <title>TimeLight Rock &amp; Boulder Polish</title>\n'
        '  <tags><string>Environment</string><string>Graphical</string></tags>\n'
        '  <visibility>0</visibility>\n'
        '  <lastUpdate xsi:nil="true" />\n'
        '</ModData>\n'
    )
    (OUT_MOD / "_KlsRockPolish.info").write_text(info_xml, encoding="utf-8")

    summary = K.inspect_mod(mod_path, include_records=5)
    assert summary.parsed_record_count == len(patches), f"Parsed {summary.parsed_record_count} != {len(patches)}"
    assert not summary.parse_warnings, f"Parse warnings: {summary.parse_warnings}"
    print(f"\nWrote {mod_path} ({mod_path.stat().st_size} bytes, {len(patches)} FoliageMesh patches, 0 warnings) in {time.time()-t0:.1f}s!")


if __name__ == "__main__":
    main()
