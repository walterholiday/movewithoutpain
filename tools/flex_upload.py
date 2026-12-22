#!/usr/bin/env python3
"""Upload Félix's new Flexibility clips to Mux, PUBLIC playback.

    cd ~/dev/movewithoutpain-backend
    export MUX_TOKEN_ID=...  MUX_TOKEN_SECRET=...
    python3 tools/flex_upload.py ~/Downloads

The folder is wherever the clips from Félix's email of 2026-12-16 were
downloaded. Writes flex_playback_ids.json, which flex_clips.py reads. Commit that
file and push to deploy; the new Hips lists then replace the old ones.

Idempotent: clips already in flex_playback_ids.json are skipped.
"""

from __future__ import annotations

import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))
from intro_upload import api, die, load, save  # noqa: E402
import program_upload  # noqa: E402
from flex_clips import CLIPS, _IDS_FILE as IDS_FILE  # noqa: E402


def clip_seconds(playback_id: str) -> int:
    """Clip length from Mux, rounded up."""
    asset_id = api("GET", f"/video/v1/playback-ids/{playback_id}")["object"]["id"]
    return math.ceil(api("GET", f"/video/v1/assets/{asset_id}")["duration"])


def main() -> None:
    if not (os.environ.get("MUX_TOKEN_ID") and os.environ.get("MUX_TOKEN_SECRET")):
        die("Set MUX_TOKEN_ID and MUX_TOKEN_SECRET first.")
    if len(sys.argv) < 2:
        die("Give the folder that holds Félix's Flexibility clips.")
    folder = os.path.expanduser(sys.argv[1])
    ids = load(IDS_FILE)
    todo = {k: c["file"] for k, c in CLIPS.items() if "file" in c and not ids.get(k)}
    missing = [f for f in todo.values() if not os.path.isfile(os.path.join(folder, f))]
    if missing:
        die(f"Missing in {folder}: {missing}")
    for key, name in todo.items():
        pid = program_upload.upload(f"flex-{key}", os.path.join(folder, name))
        ids[key] = {"id": pid, "seconds": clip_seconds(pid)}
        save(IDS_FILE, ids)
    print(f"\nDone. {len(ids)} clips in {os.path.relpath(IDS_FILE)}. Commit it and push to deploy.")


if __name__ == "__main__":
    main()
