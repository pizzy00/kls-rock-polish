"""deploy_rock_polish.py:
Installs KlsRockPolish into local Steam Kenshi mods, and optionally deploys live to hs6000.

Usage:
  python deploy_rock_polish.py                 # Local install only (G:\SteamLibrary\...\Kenshi\mods\KlsRockPolish)
  python deploy_rock_polish.py --stage-hs6000  # Also copy files to hs6000 staging/mods (no mods.cfg edit, no restart)
  python deploy_rock_polish.py --live-hs6000   # Stage on hs6000, add KlsRockPolish.mod to mods.cfg, and reload Meitou
"""

from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import tarfile
import time
from pathlib import Path

OUT_MOD = Path(r"C:\Users\PatrickMcKee\Documents\Dev-Fun\kls-rock-polish\out\KlsRockPolish")
LOCAL_KENSHI = Path(r"G:\SteamLibrary\steamapps\common\Kenshi")
LOCAL_MOD_DST = LOCAL_KENSHI / "mods" / "KlsRockPolish"
LOCAL_MODS_CFG = LOCAL_KENSHI / "data" / "mods.cfg"


def install_local(add_to_local_cfg: bool = True) -> None:
    if not (OUT_MOD / "KlsRockPolish.mod").is_file():
        raise FileNotFoundError(f"Missing built mod at {OUT_MOD}. Run build_rock_polish.py first.")

    if LOCAL_MOD_DST.exists():
        shutil.rmtree(LOCAL_MOD_DST)
    shutil.copytree(OUT_MOD, LOCAL_MOD_DST)
    mesh_count = len(list(LOCAL_MOD_DST.rglob("*.mesh")))
    print(f"[local] Installed KlsRockPolish ({mesh_count} meshes + KlsRockPolish.mod) -> {LOCAL_MOD_DST}")

    if add_to_local_cfg and LOCAL_MODS_CFG.is_file():
        lines = LOCAL_MODS_CFG.read_text(encoding="utf-8").splitlines()
        if "KlsRockPolish.mod" not in lines:
            try:
                idx = lines.index("KlsMeshUvFix.mod") + 1
            except ValueError:
                idx = len(lines)
            lines.insert(idx, "KlsRockPolish.mod")
            LOCAL_MODS_CFG.write_text("\n".join(lines) + "\n", encoding="utf-8")
            print(f"[local] Added KlsRockPolish.mod to {LOCAL_MODS_CFG} at line {idx + 1}")
        else:
            print(f"[local] KlsRockPolish.mod already listed in {LOCAL_MODS_CFG}")


def deploy_hs6000(live_restart: bool) -> None:
    tar_path = Path(r"C:\Users\PatrickMcKee\Documents\Dev-Fun\kls-rock-polish\kls_rock_polish_delta.tar")
    with tarfile.open(tar_path, "w") as tf:
        tf.add(OUT_MOD, arcname="KlsRockPolish")
    size_kb = tar_path.stat().st_size / 1024.0
    print(f"[hs6000] Packed KlsRockPolish ({size_kb:.1f} KB). Uploading to hs6000...")
    subprocess.run(["scp", str(tar_path), "hs6000:/tmp/kls_rock_polish_delta.tar"], check=True)
    tar_path.unlink(missing_ok=True)

    wire_and_restart = ""
    if live_restart:
        wire_and_restart = r"""
cp -p "$H/meitou/mods.cfg" "$H/meitou/mods.cfg.bak-$(date +%m%d-%H%M)-rockpolish"
python3 -c '
p = "/home/pizzy/meitou/mods.cfg"
lines = open(p).read().splitlines()
if "KlsRockPolish.mod" not in lines:
    try:
        idx = lines.index("KlsMeshUvFix.mod") + 1
    except ValueError:
        idx = len(lines)
    lines.insert(idx, "KlsRockPolish.mod")
    open(p, "w").write("\n".join(lines) + "\n")
'
STAMP=$(date +%m%d-%H%M%S)
echo "Triggering clean live reload via meitou/restart.sh..."
systemd-run --user --scope --quiet --unit "kls-game-start-$STAMP" bash "$H/meitou/restart.sh"
sleep 4
B=$(ls -1dt "$H"/meitou/*/Meitou-* 2>/dev/null | head -n 1)
grep -a "^mods " "$B/log.txt" | tail -n 1 || true
grep -a "^biomes " "$B/log.txt" | tail -n 1 || true
"""

    remote_sh = (
        r"""
set -e
H=/home/pizzy
D=$H/meitou/hires_textures
K=$H/.local/share/Steam/steamapps/common/Kenshi
R=/dev/shm/kenshi_ram

rm -rf "$D/KlsRockPolish"
tar -xf /tmp/kls_rock_polish_delta.tar -C "$D"
rm -f /tmp/kls_rock_polish_delta.tar

mkdir -p "$K/mods/KlsRockPolish"
rsync -a --delete "$D/KlsRockPolish/" "$K/mods/KlsRockPolish/"
if [ -d "$R/mods" ]; then
  mkdir -p "$R/mods/KlsRockPolish"
  rsync -a --delete "$D/KlsRockPolish/" "$R/mods/KlsRockPolish/"
fi
echo "Staged KlsRockPolish on hs6000 OK ($(find "$K/mods/KlsRockPolish" -name '*.mesh' | wc -l) meshes)"
"""
        + wire_and_restart
    )

    sh_local = Path(r"C:\Users\PatrickMcKee\Documents\Dev-Fun\kls-rock-polish\_deploy_rock_polish.sh")
    sh_local.write_text(remote_sh.strip() + "\n", encoding="utf-8", newline="\n")
    try:
        subprocess.run(["scp", str(sh_local), "hs6000:/tmp/deploy_rock_polish.sh"], check=True)
        res = subprocess.run(
            ["ssh", "hs6000", "bash /tmp/deploy_rock_polish.sh && rm -f /tmp/deploy_rock_polish.sh"],
            capture_output=True,
            text=True,
        )
        print(res.stdout)
        if res.stderr:
            print(res.stderr)
        if res.returncode != 0:
            raise RuntimeError(f"hs6000 deploy failed with rc={res.returncode}")
    finally:
        sh_local.unlink(missing_ok=True)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage-hs6000", action="store_true", help="Copy KlsRockPolish to hs6000 without restarting Meitou")
    ap.add_argument("--live-hs6000", action="store_true", help="Deploy to hs6000, add to mods.cfg, and reload Meitou")
    ap.add_argument("--no-local-cfg", action="store_true", help="Skip editing local data/mods.cfg")
    args = ap.parse_args()

    t0 = time.time()
    install_local(add_to_local_cfg=not args.no_local_cfg)
    if args.live_hs6000:
        deploy_hs6000(live_restart=True)
    elif args.stage_hs6000:
        deploy_hs6000(live_restart=False)
    print(f"[done] Finished in {time.time() - t0:.1f}s")


if __name__ == "__main__":
    main()
