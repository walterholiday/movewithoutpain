#!/usr/bin/env python3
"""Upload the new Flexibility hip clips to Mux, PUBLIC playback.

    cd ~/dev/movewithoutpain-backend
    export MUX_TOKEN_ID=...  MUX_TOKEN_SECRET=...
    python3 tools/flex_hip_upload.py ~/Downloads/"Felix Videos"

The folder is "Felix Videos" or "mux-ready" from Drive, wherever the mp4s were
downloaded. Writes flex_hip_playback_ids.json ({clip key: public playback id}),
which flex_hip_routines.py reads. Commit that file and push to deploy.

Only the clips that do not already have a video. Estocada baja 1 and 2 and
Rotación de cadera stay on the Mobility Routine ids in mobility_playback_ids.json;
this script does not upload them again.

Public playback, like the Mobility Routine: the app streams
https://stream.mux.com/{id}.m3u8 with no signing round-trip. Do not use
tools/mux_upload.py for these (that one refuses anything that is not signed,
and signed ids only play through a database row and GET /video/{id}).

Idempotent: keys already in flex_hip_playback_ids.json are skipped. A file that
is not in the folder yet is reported and left as a placeholder; the clips that
are there are still uploaded. Exit status is 1 when any clip is still missing.
"""

from __future__ import annotations

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))
from intro_upload import die, load, save  # noqa: E402
import program_upload  # noqa: E402
from flex_hip_routines import NEW_CLIPS, _IDS_FILE as IDS_FILE  # noqa: E402


def find_file(folder: str, names: list) -> str | None:
    listing = {entry.lower(): entry for entry in os.listdir(folder)}
    for name in names:
        hit = listing.get(name.lower())
        if hit and os.path.isfile(os.path.join(folder, hit)):
            return os.path.join(folder, hit)
    return None


def main() -> None:
    if not (os.environ.get("MUX_TOKEN_ID") and os.environ.get("MUX_TOKEN_SECRET")):
        die("Set MUX_TOKEN_ID and MUX_TOKEN_SECRET first.")
    if len(sys.argv) < 2:
        die("Give the folder that holds the Flexibility hip clips.")
    folder = os.path.expanduser(sys.argv[1])
    if not os.path.isdir(folder):
        die(f"Not a folder: {folder}")

    ids = load(IDS_FILE)
    missing = []
    for key, clip in NEW_CLIPS.items():
        if ids.get(key):
            print(f"· {key}: already uploaded ({ids[key]})")
            continue
        path = find_file(folder, clip["files"])
        if path is None:
            missing.append(f"{clip['map_label']}  (look for {clip['files'][0]})")
            print(f"· {key}: not in {folder} — still a placeholder")
            continue
        ids[key] = program_upload.upload(f"flex-hip-{key}", path)
        save(IDS_FILE, ids)
    print(f"\n{len(ids)} ids in {os.path.relpath(IDS_FILE)}.")
    if missing:
        print("Still to film or match in Drive:", file=sys.stderr)
        for line in missing:
            print(f"  - {line}", file=sys.stderr)
        sys.exit(1)
    print("Done. Commit flex_hip_playback_ids.json and push to deploy.")


if __name__ == "__main__":
    main()
