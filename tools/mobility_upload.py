#!/usr/bin/env python3
"""Upload Félix's Mobility Routine clips to Mux, PUBLIC playback.

    cd ~/dev/movewithoutpain-backend
    export MUX_TOKEN_ID=...  MUX_TOKEN_SECRET=...
    python3 tools/mobility_upload.py ~/Downloads

The folder is wherever the clips from the "Felix Videos" Drive folder were
downloaded. Writes mobility_playback_ids.json in the repo root ({clip key: public
playback id}), which mobility_program.py reads. Commit that file and push to deploy.

Clips and file names come from mobility_program.CLIPS. Idempotent: keys already
in mobility_playback_ids.json are skipped, so it can be re-run after adding clips.
"""

from __future__ import annotations

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))
from intro_upload import die, load, save  # noqa: E402
import program_upload  # noqa: E402
from mobility_program import CLIPS, _IDS_FILE as IDS_FILE  # noqa: E402


def main() -> None:
    if not (os.environ.get("MUX_TOKEN_ID") and os.environ.get("MUX_TOKEN_SECRET")):
        die("Set MUX_TOKEN_ID and MUX_TOKEN_SECRET first.")
    if len(sys.argv) < 2:
        die("Give the folder that holds Félix's Mobility clips.")
    folder = os.path.expanduser(sys.argv[1])
    ids = load(IDS_FILE)
    todo = {k: c["file"] for k, c in CLIPS.items() if not ids.get(k)}
    missing = [f for f in todo.values() if not os.path.isfile(os.path.join(folder, f))]
    if missing:
        die(f"Missing in {folder}: {missing}")
    for key in CLIPS:
        if ids.get(key):
            print(f"· {key}: already uploaded ({ids[key]})")
    for key, name in todo.items():
        ids[key] = program_upload.upload(f"mobility-{key}", os.path.join(folder, name))
        save(IDS_FILE, ids)
    print(f"\nDone. {len(ids)} ids in {os.path.relpath(IDS_FILE)}. Commit it and push to deploy.")


if __name__ == "__main__":
    main()
