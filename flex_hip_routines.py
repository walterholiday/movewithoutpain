"""Sandy's hip lists from the 2026-12-16 map (ENGLISH.png).

The drawing is titled Flexibility Routine, then Hips, then a 5 min list and a
10 min list. Shoulders is still "Working on that !!!" and is not added here.
The same drawing does not say to retire the Mobility Routine hips (the 5 and
10 min sessions in mobility_program.py) or the levelled Flexibility hips that
already use the exercise library. Both of those keep working.

These two lists are their own cards on Flexibility → Level 1 ("Hips · 5 min"
and "Hips · 10 min"). They are not extra options on the existing Hips card:
app 1.4.0 labels each option by its `minutes` and opens the first option with
that value, so a second 5 min or 10 min on the same card would never appear.

A step reuses a Mobility Routine clip when the name matches (Estocada baja 1
and 2, Rotación de cadera) and plays that clip's public Mux URL. Every other
step is a new exercise. Until its file is uploaded, the playable video fields
are null and `video_status` is "placeholder". The app tolerates that: with no
`hls_url`, no YouTube id, and no database row for GET /video/{id}, GuidedPlayer
shows the description and the timer still runs (see LiveStepPhase in the app).
A fake URL in `hls_url` would make the player retry a broken stream, so the
placeholder is a separate field, not a stand-in address.

Durations: the map gives 5 min and 10 min for the whole list and no time or
reps per exercise. The Flexibility Routine uses one minute per step
(flex_program.STEP_SECONDS), which is also what the nearby Mobility clips are
labeled ("1 min"). Every step here is therefore 60 seconds, so five steps are
exactly 5 min and ten steps are exactly 10 min. Reps text is "1 min" / "1 min",
the same label as those Mobility clips. The raw files we already have are
longer than the timer (the player loops):

    Rotación de cadera   RotaciondCadera.mp4    89 s   step stays 60 s
    Estocada baja 1      Estocada.baja1.mp4     65 s   step stays 60 s
    Estocada baja 2      Estocada.baja2.mp4     64 s   step stays 60 s

Names and the one-line descriptions of the new exercises are drafted in the
same style as the Mobility clips. The map only gives the order and the names.
"""

from __future__ import annotations

import json as _json
import os as _os
from typing import Optional

from mobility_program import CLIPS as MOBILITY_CLIPS, MOBILITY_PLAYBACK_IDS

_HERE = _os.path.dirname(_os.path.abspath(__file__))
_IDS_FILE = _os.path.join(_HERE, "flex_hip_playback_ids.json")

# One minute, so the 5-step list is 5 min and the 10-step list is 10 min.
STEP_SECONDS = 60

# Synthetic ids, above the Mobility Routine's 9000-9010 block.
_NEW_ID_BASE = 9100


def _load_ids() -> dict:
    try:
        with open(_IDS_FILE, encoding="utf-8") as fh:
            data = _json.load(fh)
    except FileNotFoundError:
        return {}
    if not isinstance(data, dict):
        raise ValueError(f"{_IDS_FILE} must be a JSON object of clip key to playback id")
    return data


# key -> public Mux playback id. Empty until tools/flex_hip_upload.py runs.
# Read live so a test, or a deploy that only updates this file, is picked up.
FLEX_HIP_PLAYBACK_IDS: dict = _load_ids()

# New clips. `files` are the names to look for in Drive ("Felix Videos" or
# "mux-ready"), canonical name first. The 5 min box writes the second high
# lunge as "Estocada.Alra2"; that spelling is accepted as an alias.
NEW_CLIPS: dict = {
    "rotation-anteversion": {
        "id": _NEW_ID_BASE + 0,
        "part": None,
        "map_label": "Rotacion-Anteversion",
        "files": ["Rotacion-Anteversion.mp4", "Rotacion.Anteversion.mp4"],
        "name_en": "Rotation & Anteversion",
        "name_es": "Rotación-Anteversión",
        "description_en": "Rotate your hips, then tilt the pelvis forward and back, slowly and with control.",
        "description_es": "Rota las caderas y luego inclina la pelvis hacia delante y hacia atrás, despacio y con control.",
    },
    "high-lunge-1": {
        "id": _NEW_ID_BASE + 1,
        "part": "1",
        "map_label": "Estocada alta 1",
        "files": ["Estocada.alta1.mp4", "Estocada.Alta1.mp4"],
        "name_en": "High Lunge",
        "name_es": "Estocada alta",
        "description_en": "Front knee bent and back leg long. Stay tall and sink the hips.",
        "description_es": "Rodilla de delante flexionada y pierna de atrás larga. El torso alto y la cadera baja.",
    },
    "high-lunge-2": {
        "id": _NEW_ID_BASE + 2,
        "part": "2",
        "map_label": "Estocada alta 2",
        "files": ["Estocada.alta2.mp4", "Estocada.Alta2.mp4", "Estocada.Alra2.mp4"],
        "name_en": "High Lunge",
        "name_es": "Estocada alta",
        "description_en": "Front knee bent and back leg long. Stay tall and sink the hips.",
        "description_es": "Rodilla de delante flexionada y pierna de atrás larga. El torso alto y la cadera baja.",
    },
    "hip-circle-1": {
        "id": _NEW_ID_BASE + 3,
        "part": "1",
        "map_label": "Circulo cadera 1",
        "files": ["circulo.cadera1.mp4", "Circulo.cadera1.mp4", "circulo.cadera.1.mp4"],
        "name_en": "Hip Circles",
        "name_es": "Círculos de cadera",
        "description_en": "Draw a wide circle from the hip, without moving your torso.",
        "description_es": "Dibuja un círculo amplio desde la cadera, sin mover el torso.",
    },
    "hip-circle-2": {
        "id": _NEW_ID_BASE + 4,
        "part": "2",
        "map_label": "Circulo cadera 2",
        "files": ["circulo.cadera2.mp4", "Circulo.cadera2.mp4", "circulo.cadera.2.mp4"],
        "name_en": "Hip Circles",
        "name_es": "Círculos de cadera",
        "description_en": "Draw a wide circle from the hip, without moving your torso.",
        "description_es": "Dibuja un círculo amplio desde la cadera, sin mover el torso.",
    },
    "battement-lying-1": {
        "id": _NEW_ID_BASE + 5,
        "part": "1",
        "map_label": "Battement acostado 1",
        "files": ["battement.acostado1.mp4", "Battement.acostado1.mp4", "battemaacostado1.mp4"],
        "name_en": "Lying Leg Raise (Battement)",
        "name_es": "Battement acostado",
        "description_en": "Lying on your back, raise one leg up and lower it with control.",
        "description_es": "Boca arriba, eleva una pierna y bájala controlando el peso.",
    },
    "battement-lying-2": {
        "id": _NEW_ID_BASE + 6,
        "part": "2",
        "map_label": "Battement acostado 2",
        "files": ["battement.acostado2.mp4", "battement.Acostado2.mp4", "Battement.acostado2.mp4"],
        "name_en": "Lying Leg Raise (Battement)",
        "name_es": "Battement acostado",
        "description_en": "Lying on your back, raise one leg up and lower it with control.",
        "description_es": "Boca arriba, eleva una pierna y bájala controlando el peso.",
    },
    "wall-opening": {
        "id": _NEW_ID_BASE + 7,
        "part": None,
        "map_label": "Apertura pared",
        "files": ["apertura.pared.mp4", "Apertura.pared.mp4"],
        "name_en": "Wall Hip Opening",
        "name_es": "Apertura en la pared",
        "description_en": "Use the wall to open your hips and breathe out as they relax.",
        "description_es": "Apóyate en la pared para abrir las caderas y exhala mientras se relajan.",
    },
}

# Reused Mobility Routine keys keep that module's ids (9000 + index in CLIPS):
# hip-rotation 9001, low-lunge-1 9008, low-lunge-2 9009.

# Sandy's order.
HIPS_5 = [
    "rotation-anteversion",
    "low-lunge-1",
    "low-lunge-2",
    "high-lunge-1",
    "high-lunge-2",
]
HIPS_10 = [
    "hip-rotation",
    "hip-circle-1",
    "hip-circle-2",
    "low-lunge-1",
    "low-lunge-2",
    "high-lunge-1",
    "high-lunge-2",
    "battement-lying-1",
    "battement-lying-2",
    "wall-opening",
]

ROUTINES = [
    {
        "slug": "hips-5",
        "steps": HIPS_5,
        "name_en": "Hips · 5 min",
        "name_es": "Caderas · 5 min",
        "description_en": "Rotation, anteversion and lunges for your hips.",
        "description_es": "Rotación, anteversión y estocadas para tus caderas.",
    },
    {
        "slug": "hips-10",
        "steps": HIPS_10,
        "name_en": "Hips · 10 min",
        "name_es": "Caderas · 10 min",
        "description_en": "Hip rotation, circles, lunges, battements and a wall opening.",
        "description_es": "Rotación de cadera, círculos, estocadas, battements y apertura en la pared.",
    },
]


def _playback_id(key: str) -> Optional[str]:
    if key in MOBILITY_CLIPS:
        pid = MOBILITY_PLAYBACK_IDS.get(key)
    else:
        pid = FLEX_HIP_PLAYBACK_IDS.get(key)
    return pid or None


def _exercise(key: str) -> dict:
    """One step's exercise. Reused clips keep the Mobility Routine id and text."""
    pid = _playback_id(key)
    if key in MOBILITY_CLIPS:
        clip = MOBILITY_CLIPS[key]
        exercise_id = 9000 + list(MOBILITY_CLIPS).index(key)
        part = clip.get("side")
        video_file = clip["file"]
        name_en, name_es = clip["name_en"], clip["name_es"]
        description_en, description_es = clip["description_en"], clip["description_es"]
        category = "mobility"
    else:
        clip = NEW_CLIPS[key]
        exercise_id = clip["id"]
        part = clip.get("part")
        video_file = clip["files"][0]
        name_en, name_es = clip["name_en"], clip["name_es"]
        description_en, description_es = clip["description_en"], clip["description_es"]
        category = "stretches"
    return {
        "exercise": {
            "id": exercise_id,
            "category": category,
            "order": 0,
            "name_en": name_en,
            "name_es": name_es,
            "description_en": description_en,
            "description_es": description_es,
            "reps_or_time_en": "1 min",
            "reps_or_time_es": "1 min",
            "tips_en": None,
            "tips_es": None,
            "youtube_video_id": None,
            "mux_playback_id": None,
            # Public Mux HLS, same as the Mobility Routine. Null until uploaded.
            # The app shows the description when this and YouTube are both missing.
            "hls_url": f"https://stream.mux.com/{pid}.m3u8" if pid else None,
            "tier": "free",
            "unlocked": True,
            "video_file": video_file,
            "video_status": "ready" if pid else "placeholder",
        },
        "duration_s": STEP_SECONDS,
        "side": None,
        "part": part,
    }


def flex_hip_routines() -> list:
    """Two Level-1 Flexibility cards. Always returned, even when a video is missing."""
    routines = []
    for meta in ROUTINES:
        steps = [_exercise(key) for key in meta["steps"]]
        routines.append({
            "slug": meta["slug"],
            "level": 1,
            "name_en": meta["name_en"],
            "name_es": meta["name_es"],
            "description_en": meta["description_en"],
            "description_es": meta["description_es"],
            "category": "flexibility",
            "intro_playback_id": None,
            "duration_s": sum(step["duration_s"] for step in steps),
            "exercise_count": len(steps),
            "premium": False,
            "unlocked": True,
            "steps": steps,
        })
    return routines
