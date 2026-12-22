"""Félix's Flexibility clips (Sandy's map of 2026-12-16, "ENGLISH.png"):

    Flexibility Routine → Hips      → 5 min, 10 min
                        → Shoulders → 5 min ("Working on that !!!")

The lists are Level 1 of the Flexibility Routine (flex_program.LEVELS). A step
that is a string is a clip from here, played straight from public Mux HLS like
the Mobility Routine. A step lasts as long as its clip, because each clip has its
own on-screen timer and the two should end together. The battement clips have no
timer and run about 30 seconds, so they loop until the minute is up (MIN_SECONDS).

The map needs 11 different clips and Félix sent 11 files. Six are already on Mux
for the Mobility Routine and are reused; the other five are uploaded by
tools/flex_upload.py, which writes flex_playback_ids.json
({clip key: {"id": public playback id, "seconds": clip length}}).

How the map's names match the files:
    Rotacion-Anteversion    Anteversion-Retroversion.mp4   (Mobility "anteversion")
    Rotacion cadera         RotaciondCadera.mp4            (Mobility "hip-rotation")
    circulo.cadera 1        Circul.Cadera1.mp4             (Mobility "knee-circles-1")
    circulo.cadera2         ciruclo.rodilla2.mp4           (Mobility "knee-circles-2", its mirror image)
    battemaacostado1        battemanAcostadox10.mp4
    battement.Acostado2     BattemanAcostaoIzq.mp4
    apertura.pared          Apreturapared.mp4

Names and descriptions are DRAFTS; Sandy/Félix to confirm.
"""

from __future__ import annotations

import json as _json
import os as _os
from typing import Optional

import mobility_program

_IDS_FILE = _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "flex_playback_ids.json")


def _load_ids() -> dict:
    try:
        with open(_IDS_FILE, encoding="utf-8") as fh:
            return _json.load(fh)
    except FileNotFoundError:
        return {}


FLEX_PLAYBACK_IDS: dict = _load_ids()

_CIRCLES = {
    "name_en": "Hip Circles", "name_es": "Círculos de cadera",
    "description_en": "On all fours, draw big, slow circles from the hip.",
    "description_es": "En cuatro apoyos, dibuja círculos grandes y lentos desde la cadera.",
}
_HIGH_LUNGE = {
    "name_en": "High Lunge", "name_es": "Estocada alta",
    "description_en": "Front knee bent, back leg long. Stay tall and sink your hips.",
    "description_es": "Rodilla de delante flexionada y pierna de atrás larga. Torso alto, baja la cadera.",
}
_BATTEMENT = {
    "name_en": "Lying Leg Raise (Battement)", "name_es": "Battement acostado",
    "description_en": "Lying down, raise one leg and lower it with control.",
    "description_es": "Acostada, eleva una pierna y bájala con control.",
}

# `mobility`: reuse that Mobility Routine clip (its video, length and, unless
# given here, its text). `file`: Félix's file name, uploaded by tools/flex_upload.py.
CLIPS: dict = {
    "anteversion": {"mobility": "anteversion"},
    "hip-rotation": {"mobility": "hip-rotation"},
    "hip-circles-1": {"mobility": "knee-circles-1", "part": "1", **_CIRCLES},
    "hip-circles-2": {"mobility": "knee-circles-2", "part": "2", **_CIRCLES},
    "low-lunge-1": {"mobility": "low-lunge-1", "part": "1"},
    "low-lunge-2": {"mobility": "low-lunge-2", "part": "2"},
    "high-lunge-1": {"file": "estocada.Alta1.mp4", "part": "1", **_HIGH_LUNGE},
    "high-lunge-2": {"file": "Estocada.alta2.mp4", "part": "2", **_HIGH_LUNGE},
    "battement-1": {"file": "battemanAcostadox10.mp4", "part": "1", **_BATTEMENT},
    "battement-2": {"file": "BattemanAcostaoIzq.mp4", "part": "2", **_BATTEMENT},
    "wall-opening": {
        "file": "Apreturapared.mp4",
        "name_en": "Wall Hip Opening", "name_es": "Apertura en la pared",
        "description_en": "Use the wall to open your hips, and breathe out as they relax.",
        "description_es": "Usa la pared para abrir las caderas y exhala mientras se relajan.",
    },
}

# Synthetic exercise ids, clear of the library's and of Mobility's 9000 block.
_ID_BASE = 9100

# A shorter clip loops to fill the minute.
MIN_SECONDS = 60


def _video(key: str) -> Optional[tuple]:
    """(public playback id, seconds), or None while the clip is not uploaded."""
    source = CLIPS[key].get("mobility")
    if source:
        pid = mobility_program.MOBILITY_PLAYBACK_IDS.get(source)
        return (pid, mobility_program.CLIPS[source]["seconds"]) if pid else None
    entry = FLEX_PLAYBACK_IDS.get(key)
    return (entry["id"], entry["seconds"]) if entry else None


def ready(key: str) -> bool:
    return _video(key) is not None


def step(key: str, unlocked: bool) -> dict:
    """One guided step for a clip that is `ready`. The stream is withheld when locked."""
    clip = {**mobility_program.CLIPS.get(CLIPS[key].get("mobility"), {}), **CLIPS[key]}
    pid, seconds = _video(key)
    return {
        "exercise": {
            "id": _ID_BASE + list(CLIPS).index(key),
            "category": "stretches",
            "order": 0,
            **{f: clip[f] for f in ("name_en", "name_es", "description_en", "description_es")},
            "reps_or_time_en": "1 min", "reps_or_time_es": "1 min",
            "tips_en": None, "tips_es": None,
            "youtube_video_id": None,
            "mux_playback_id": None,
            "tier": "free",
            "unlocked": unlocked,
            "hls_url": f"https://stream.mux.com/{pid}.m3u8" if unlocked else None,
        },
        "duration_s": max(seconds, MIN_SECONDS),
        "side": None,
        "part": clip.get("part"),
    }
