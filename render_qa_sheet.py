"""render_qa_sheet.py: Renders a high-clarity Before vs After 3D software-rasterized QA sheet
(with bilinear-filtered rock diffuse + normal-mapped lighting + UV texture sampling) comparing
vanilla rough low-poly textureless boulders against KlsRockPolish v2 shape-matched boulders.
"""
import struct
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

DATA = Path(r"G:\SteamLibrary\steamapps\common\Kenshi\data")
MODS = Path(r"G:\SteamLibrary\steamapps\common\Kenshi\mods")
OUT_MOD = Path(r"C:\Users\PatrickMcKee\Documents\Dev-Fun\kls-rock-polish\out\KlsRockPolish")
QA_PNG = Path(r"C:\Users\PatrickMcKee\Documents\Dev-Fun\kls-rock-polish\rock_polish_qa.png")

SAMPLES = [
    ("Bouldersmall15.mesh", "Akakus_Purple_Rocks_DIF.dds", "PlainSandstoneLoop_NML.dds", 0.72),
    ("Bouldersmall21.mesh", "Akakus_Purple_Rocks_DIF.dds", "PlainSandstoneLoop_NML.dds", 0.72),
    ("Boulder01.mesh", "Landtexture_Rocksurface01_DIF.dds", "ScarredRock_NML.dds", 0.88),
    ("Boulder04.mesh", "Landtexture_Rocksurface01_DIF.dds", "ScarredRock_NML.dds", 0.88),
    ("Boulderbig08.mesh", "ScarredRock_DIF.dds", "ScarredRock_NML.dds", 0.95),
    ("FlatSlab01.mesh", "Bedded_Sandstone_DIF.dds", "Bedded_Sandstone_NML.dds", 0.72),
    ("SmoothBoulder01.mesh", "Landtexture_Swamp_Rocksurface01_DIF.dds", "PlainSandstoneLoop_NML.dds", 0.78),
    ("Bouldersmall18.mesh", "PlainSandstoneLoop_DIF.dds", "PlainSandstoneLoop_NML.dds", 0.80),
]


def load_full_mesh(path: Path):
    raw = path.read_bytes()
    pos = raw.find(b"\n", 2) + 1
    while pos + 6 <= len(raw):
        cid, clen = struct.unpack_from("<HI", raw, pos)
        if clen < 6:
            break
        cend = min(len(raw), pos + clen)
        if cid == 0x3000:
            q = pos + 7
            while q + 6 <= cend:
                scid, sclen = struct.unpack_from("<HI", raw, q)
                if sclen < 6:
                    break
                scend = min(cend, q + sclen)
                if scid == 0x4000:
                    sp = raw.find(b"\n", q + 6) + 1
                    sp += 1
                    ic = struct.unpack_from("<I", raw, sp)[0]
                    sp += 4
                    i32 = raw[sp]
                    sp += 1
                    idx = np.frombuffer(raw, dtype="<u4" if i32 else "<u2", count=ic, offset=sp).astype(np.int32).reshape(-1, 3)
                    sp += ic * (4 if i32 else 2)
                    gcid, gclen = struct.unpack_from("<HI", raw, sp)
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

                    def read_el(sem, nf):
                        el = next((e for e in elems if e[2] == sem), None)
                        if not el or el[0] not in bufs:
                            return None
                        vs, off = bufs[el[0]]
                        arr = np.frombuffer(raw, dtype=np.uint8, count=vc * vs, offset=off).reshape(vc, vs)
                        return np.frombuffer(arr[:, el[3] : el[3] + nf * 4].copy(), dtype="<f4").reshape(vc, nf)

                    return read_el(1, 3), read_el(4, 3), read_el(7, 2), read_el(9, 3), read_el(8, 3), idx
                q = scend
        pos = cend
    raise RuntimeError(f"Failed to load {path}")


def sample_bilinear(tex: np.ndarray, u: np.ndarray, v: np.ndarray) -> np.ndarray:
    h, w = tex.shape[:2]
    fx = (u % 1.0) * w - 0.5
    fy = (v % 1.0) * h - 0.5
    x0 = np.floor(fx).astype(np.int32)
    y0 = np.floor(fy).astype(np.int32)
    dx = (fx - x0)[:, None]
    dy = (fy - y0)[:, None]
    x0 %= w
    y0 %= h
    x1 = (x0 + 1) % w
    y1 = (y0 + 1) % h
    c00 = tex[y0, x0]
    c10 = tex[y0, x1]
    c01 = tex[y1, x0]
    c11 = tex[y1, x1]
    return (c00 * (1.0 - dx) + c10 * dx) * (1.0 - dy) + (c01 * (1.0 - dx) + c11 * dx) * dy


def rasterize_rock(verts, nrms, uvs, tans, bins, faces, dif_arr, nml_arr, tile, simulated_before=False, W=320, H=280):
    ctr = 0.5 * (verts.min(axis=0) + verts.max(axis=0))
    span = max(1e-4, float(np.linalg.norm(verts.max(axis=0) - verts.min(axis=0))))
    v = (verts - ctr) / (span * 0.54)

    yaw, pitch = np.radians(32), np.radians(22)
    cy, sy = np.cos(yaw), np.sin(yaw)
    cp, sp = np.cos(pitch), np.sin(pitch)
    rot = np.array([[cy, 0, sy], [sp * sy, cp, -sp * cy], [-cp * sy, sp, cp * cy]], dtype=np.float32)

    vr = v @ rot.T
    if nrms is None:
        nrms = np.zeros_like(verts)
        fn = np.cross(verts[faces[:, 1]] - verts[faces[:, 0]], verts[faces[:, 2]] - verts[faces[:, 0]])
        for ci in range(3):
            np.add.at(nrms, faces[:, ci], fn)
        nrms /= np.maximum(np.linalg.norm(nrms, axis=1, keepdims=True), 1e-6)
    nr = nrms @ rot.T
    tr = (tans @ rot.T) if tans is not None else None
    br = (bins @ rot.T) if bins is not None else None

    sx = vr[:, 0] * (W * 0.43) + W * 0.5
    sy_p = -vr[:, 1] * (H * 0.43) + H * 0.54
    sz = vr[:, 2]

    fb = np.full((H, W, 3), (24, 26, 30), dtype=np.float32)
    zb = np.full((H, W), -1e9, dtype=np.float32)
    light = np.array([0.48, 0.72, 0.50], dtype=np.float32)
    light /= np.linalg.norm(light)

    for f in faces:
        i0, i1, i2 = int(f[0]), int(f[1]), int(f[2])
        x0, y0, z0 = sx[i0], sy_p[i0], sz[i0]
        x1, y1, z1 = sx[i1], sy_p[i1], sz[i1]
        x2, y2, z2 = sx[i2], sy_p[i2], sz[i2]
        area = (x1 - x0) * (y2 - y0) - (y1 - y0) * (x2 - x0)
        if abs(area) < 0.25:
            continue
        minx = max(0, int(np.floor(min(x0, x1, x2))))
        maxx = min(W - 1, int(np.ceil(max(x0, x1, x2))))
        miny = max(0, int(np.floor(min(y0, y1, y2))))
        maxy = min(H - 1, int(np.ceil(max(y0, y1, y2))))
        if minx > maxx or miny > maxy:
            continue
        xs = np.arange(minx, maxx + 1, dtype=np.float32) + 0.5
        ys = np.arange(miny, maxy + 1, dtype=np.float32) + 0.5
        gx, gy = np.meshgrid(xs, ys)
        w0 = ((x1 - gx) * (y2 - gy) - (y1 - gy) * (x2 - gx)) / area
        w1 = ((x2 - gx) * (y0 - gy) - (y2 - gy) * (x0 - gx)) / area
        w2 = 1.0 - w0 - w1
        mask = (w0 >= -1e-4) & (w1 >= -1e-4) & (w2 >= -1e-4)
        if not mask.any():
            continue
        z = w0 * z0 + w1 * z1 + w2 * z2
        z_slice = zb[miny : maxy + 1, minx : maxx + 1]
        vis = mask & (z > z_slice)
        if not vis.any():
            continue
        z_slice[vis] = z[vis]

        b0, b1, b2 = w0[vis], w1[vis], w2[vis]
        n = b0[:, None] * nr[i0] + b1[:, None] * nr[i1] + b2[:, None] * nr[i2]
        n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-6)

        if simulated_before:
            p3 = b0[:, None] * vr[i0] + b1[:, None] * vr[i1] + b2[:, None] * vr[i2]
            alb = sample_bilinear(dif_arr, p3[:, 0] * 0.012 + 0.35, p3[:, 1] * 0.012 + 0.35) * 1.30
            ndotl = np.clip(n @ light, 0.0, 1.0)
            col = alb * (0.34 + 0.90 * ndotl[:, None])
        else:
            uv_p = (b0[:, None] * uvs[i0] + b1[:, None] * uvs[i1] + b2[:, None] * uvs[i2]) * tile
            alb = sample_bilinear(dif_arr, uv_p[:, 0], uv_p[:, 1]) * 1.30
            tn = sample_bilinear(nml_arr, uv_p[:, 0], uv_p[:, 1]) * 2.0 - 1.0
            if tr is not None and br is not None:
                t = b0[:, None] * tr[i0] + b1[:, None] * tr[i1] + b2[:, None] * tr[i2]
                b = b0[:, None] * br[i0] + b1[:, None] * br[i1] + b2[:, None] * br[i2]
                t /= np.maximum(np.linalg.norm(t, axis=1, keepdims=True), 1e-6)
                b /= np.maximum(np.linalg.norm(b, axis=1, keepdims=True), 1e-6)
                n_lit = t * tn[:, 0:1] + b * tn[:, 1:2] + n * tn[:, 2:3]
                n_lit /= np.maximum(np.linalg.norm(n_lit, axis=1, keepdims=True), 1e-6)
            else:
                n_lit = n
            ndotl = np.clip(n_lit @ light, 0.0, 1.0)
            hemi = 0.28 + 0.14 * (0.5 + 0.5 * n_lit[:, 1:2])
            col = alb * (hemi + 0.95 * ndotl[:, None])

        fb_slice = fb[miny : maxy + 1, minx : maxx + 1]
        fb_slice[vis] = np.clip(col * 255.0, 0, 255)

    return Image.fromarray(fb.astype(np.uint8))


def main():
    data_dds = {p.name.lower(): p for p in DATA.rglob("*.dds")}
    mod_dds = {}
    for mp in sorted(MODS.glob("KlsHiRes*")):
        for p in mp.rglob("*.dds"):
            mod_dds[p.name.lower()] = p

    def load_tex(fn):
        p = mod_dds.get(fn.lower()) or data_dds.get(fn.lower())
        im = Image.open(p).convert("RGB").resize((512, 512), Image.LANCZOS)
        return np.asarray(im, dtype=np.float32) / 255.0

    rows = []
    for mname, dif_fn, nml_fn, tile in SAMPLES:
        v_src = next(DATA.rglob(mname))
        m_src = next(OUT_MOD.rglob(mname))
        dif = load_tex(dif_fn)
        nml = load_tex(nml_fn)

        v0, n0, u0, t0, b0, f0 = load_full_mesh(v_src)
        v1, n1, u1, t1, b1, f1 = load_full_mesh(m_src)

        im_before = rasterize_rock(v0, n0, u0, t0, b0, f0, dif, nml, tile, simulated_before=True)
        im_after = rasterize_rock(v1, n1, u1, t1, b1, f1, dif, nml, tile, simulated_before=False)

        for im, lbl, col in [
            (im_before, f"BEFORE: {mname[:-5]} ({len(f0)}t, vanilla)", (255, 130, 120)),
            (im_after, f"AFTER: {mname[:-5]} ({len(f1)}t, clean UV)", (130, 255, 160)),
        ]:
            d = ImageDraw.Draw(im)
            d.rectangle([0, 0, 320, 22], fill=(12, 14, 18))
            d.text((6, 4), lbl, fill=col)

        pair = Image.new("RGB", (644, 280), (45, 50, 58))
        pair.paste(im_before, (0, 0))
        pair.paste(im_after, (324, 0))
        rows.append(pair)

    sheet = Image.new("RGB", (644 * 2 + 12, 284 * 4), (12, 14, 18))
    for i, p in enumerate(rows):
        sheet.paste(p, ((i % 2) * 656, (i // 2) * 284))
    sheet.save(QA_PNG)
    print(f"Saved {QA_PNG}")


if __name__ == "__main__":
    main()
