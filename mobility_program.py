"""Mobility Routine (Sandy's diagram of 2026-12-04, "ENGLISH.jpg"):

    Mobility Routine → body area (Hips, Shoulders) → 5 or 10 min

Same shape as the Flexibility Routine (flex_program.py), with a single level, so
the app draws it with the same screens. Unlike the Flexibility Routine, these
steps are Félix's new clips, not rows of the exercise library: each clip already
has its own on-screen one-minute timer, so a step lasts as long as its clip and
the app plays it straight from Mux (public playback, like the Morning Routine).

Videos: uploaded by tools/mobility_upload.py from the "Felix Videos" Drive folder,
which writes mobility_playback_ids.json ({clip key: public playback id}). An
option whose clips are not all uploaded yet is left out, and an area with no
options shows "Coming soon" in the app, so the server can deploy before upload.

Shoulders: Sandy is still working on it ("Working on that !!!"), so it has no
options. Rotacion.hombros.mp4 is already in Drive; when the list is ready, add
its keys to CLIPS and SHOULDERS and run the upload again. No app update needed.

Premium: free for now (PREMIUM = False). Setting it to True withholds the
playback ids from callers without a verified subscription and the app sends them
to the paywall. Names and descriptions are Claude's DRAFTS from Félix's file
names; Sandy/Félix to confirm.
"""

from __future__ import annotations

import json as _json
import os as _os
from typing import Optional

PREMIUM = False

_HERE = _os.path.dirname(_os.path.abspath(__file__))
_IDS_FILE = _os.path.join(_HERE, "mobility_playback_ids.json")


def _load_ids() -> dict:
    try:
        with open(_IDS_FILE, encoding="utf-8") as fh:
            return _json.load(fh)
    except FileNotFoundError:
        return {}


MOBILITY_PLAYBACK_IDS: dict = _load_ids()

# key -> Félix's file name in "Felix Videos", clip length in seconds (ffprobe,
# rounded up), and the draft names. `side` is "1"/"2" for the two halves of a
# one-sided exercise (which leg each file shows is not named in the files).
CLIPS: dict = {
    "anteversion": {
        "file": "Anteversion-Retroversion.mp4", "seconds": 110,
        "name_en": "Pelvic Tilts (Anteversion & Retroversion)", "name_es": "Anteversión y retroversión",
        "description_en": "Tilt your pelvis forward and back, slowly and with control.",
        "description_es": "Inclina la pelvis hacia delante y hacia atrás, despacio y con control.",
    },
    "hip-rotation": {
        "file": "RotaciondCadera.mp4", "seconds": 89,
        "name_en": "Hip Rotation", "name_es": "Rotación de cadera",
        "description_en": "Seated, rotate your hips from side to side.",
        "description_es": "Sentada, rota las caderas de un lado a otro.",
    },
    "floor-kick": {
        "file": "patada.piso.mp4", "seconds": 68,
        "name_en": "Floor Kicks", "name_es": "Patada en el piso",
        "description_en": "Lying on your back, kick one leg up toward the ceiling.",
        "description_es": "Boca arriba, lleva una pierna hacia el techo.",
    },
    "knee-circles-1": {
        "file": "Circul.Cadera1.mp4", "seconds": 68, "side": "1",
        "name_en": "Knee Circles", "name_es": "Círculos de rodilla",
        "description_en": "On all fours, draw big circles with your knee.",
        "description_es": "En cuatro apoyos, dibuja círculos grandes con la rodilla.",
    },
    "knee-circles-2": {
        "file": "ciruclo.rodilla2.mp4", "seconds": 68, "side": "2",
        "name_en": "Knee Circles", "name_es": "Círculos de rodilla",
        "description_en": "On all fours, draw big circles with your knee.",
        "description_es": "En cuatro apoyos, dibuja círculos grandes con la rodilla.",
    },
    "internal-rotation": {
        "file": "Rot.Interna.mp4", "seconds": 69,
        "name_en": "Internal Hip Rotation", "name_es": "Rotación interna",
        "description_en": "Seated, bring your knees in to rotate the hips inward.",
        "description_es": "Sentada, lleva las rodillas hacia dentro para rotar la cadera.",
    },
    "raised-rotation-1": {
        "file": "Rot.Elevada1.mp4", "seconds": 70, "side": "1",
        "name_en": "Raised Hip Rotation", "name_es": "Rotación elevada",
        "description_en": "From a seated 90/90, lift and rotate the back leg.",
        "description_es": "Desde 90/90 sentada, eleva y rota la pierna de atrás.",
    },
    "raised-rotation-2": {
        "file": "Rot.Elevada2.mp4", "seconds": 75, "side": "2",
        "name_en": "Raised Hip Rotation", "name_es": "Rotación elevada",
        "description_en": "From a seated 90/90, lift and rotate the back leg.",
        "description_es": "Desde 90/90 sentada, eleva y rota la pierna de atrás.",
    },
    "low-lunge-1": {
        "file": "Estocada.baja1.mp4", "seconds": 65, "side": "1",
        "name_en": "Low Lunge", "name_es": "Estocada baja",
        "description_en": "Back knee down, sink your hips forward and stay tall.",
        "description_es": "Rodilla de atrás en el suelo, lleva la cadera hacia delante.",
    },
    "low-lunge-2": {
        "file": "Estocada.baja2.mp4", "seconds": 64, "side": "2",
        "name_en": "Low Lunge", "name_es": "Estocada baja",
        "description_en": "Back knee down, sink your hips forward and stay tall.",
        "description_es": "Rodilla de atrás en el suelo, lleva la cadera hacia delante.",
    },
    "deep-flexion": {
        "file": "Flex.deep.mp4", "seconds": 68,
        "name_en": "Deep Hip Flexion", "name_es": "Flexión profunda",
        "description_en": "Wide stance, fold forward and let your hips sink.",
        "description_es": "Piernas abiertas, flexiona hacia delante y deja caer la cadera.",
    },
}

# Sandy's lists, in her order.
HIPS = {
    5: ["anteversion", "hip-rotation", "floor-kick", "knee-circles-1", "knee-circles-2"],
    10: ["anteversion", "knee-circles-1", "knee-circles-2", "floor-kick", "internal-rotation",
         "raised-rotation-1", "raised-rotation-2", "low-lunge-1", "low-lunge-2", "deep-flexion"],
}
SHOULDERS: dict = {5: []}  # Sandy: "Working on that !!!"

AREAS = [
    {"slug": "hips", "icon": "🧘", "options": HIPS,
     "name_en": "Hips", "name_es": "Caderas",
     "description_en": "Free your hips with controlled movement.",
     "description_es": "Libera tus caderas con movimiento controlado."},
    {"slug": "shoulders", "icon": "🙆", "options": SHOULDERS,
     "name_en": "Shoulders", "name_es": "Hombros",
     "description_en": "Release your shoulders and upper back.",
     "description_es": "Suelta tus hombros y la parte alta de la espalda."},
]

# Synthetic exercise ids, far from the library's, so they never collide.
_ID_BASE = 9000


def _exercise(key: str, index: int, unlocked: bool) -> dict:
    c = CLIPS[key]
    pid = MOBILITY_PLAYBACK_IDS.get(key)
    return {
        "id": _ID_BASE + index,
        "category": "mobility",
        "order": 0,
        "name_en": c["name_en"], "name_es": c["name_es"],
        "description_en": c["description_en"], "description_es": c["description_es"],
        "reps_or_time_en": "1 min", "reps_or_time_es": "1 min",
        "tips_en": None, "tips_es": None,
        "youtube_video_id": None,
        "mux_playback_id": None,
        "tier": "premium" if PREMIUM else "free",
        "unlocked": unlocked,
        # Played directly by the app (public Mux HLS); withheld when locked.
        "hls_url": f"https://stream.mux.com/{pid}.m3u8" if (pid and unlocked) else None,
    }


def _option(keys: list, minutes: int, unlocked: bool) -> Optional[dict]:
    if not keys or any(not MOBILITY_PLAYBACK_IDS.get(k) for k in keys):
        return None
    order = list(CLIPS)
    steps = [
        {"exercise": _exercise(k, order.index(k), unlocked), "duration_s": CLIPS[k]["seconds"],
         "side": None, "part": CLIPS[k].get("side")}
        for k in keys
    ]
    return {
        "category": "mobility",
        "intro_playback_id": None,
        "minutes": minutes,
        "duration_s": sum(s["duration_s"] for s in steps),
        "exercise_count": len(steps),
        "premium": PREMIUM,
        "unlocked": unlocked,
        "steps": steps,
    }


def mobility_view(has_premium: bool) -> dict:
    """The `mobility_program` block of GET /guided (same shape as flex_program)."""
    unlocked = has_premium or not PREMIUM
    areas = []
    for area in AREAS:
        options = []
        for minutes, keys in area["options"].items():
            o = _option(keys, minutes, unlocked)
            if o is not None:
                options.append(o)
        areas.append({
            "slug": area["slug"], "icon": area["icon"],
            **{f"{k}_{lang}": area[f"{k}_{lang}"] for k in ("name", "description") for lang in ("en", "es")},
            "options": options,
        })
    return {
        "name_en": "Mobility Routine", "name_es": "Rutina de movilidad",
        "subtitle_en": "Choose your area and duration.", "subtitle_es": "Elige la zona y la duración.",
        "levels": [{
            "level": 1, "name_en": "Mobility", "name_es": "Movilidad",
            "premium": PREMIUM, "unlocked": unlocked, "areas": areas,
        }],
    }
