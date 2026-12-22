"""Flexibility Routine in levels (Sandy's email of 2026-12-02, "App Improvements."):

    Flexibility Routine → Level → body area (Hips, Feet & Ankles, Hamstrings) → 5 or 10 min

Every option is a list of one-minute exercises shown top to bottom. The app marks
each minute done as it finishes and moves the progress line to the next one.
Exercises get gradually harder from Level 1 to Level 3.

A step points at an existing exercise by its `order` (Sandy's "Exercise N"),
optionally with a side for one-leg exercises, so 10 minutes can do the right and
the left leg as two separate minutes:

    3              -> Exercise 3, 1 minute
    (12, "right")  -> Exercise 12, right leg, 1 minute

A string step is one of Félix's own clips (flex_clips.py) and lasts as long as the
clip, or a minute if the clip is shorter. Level 1 Hips is Sandy's map of 2026-12-16. Until every clip in a list is
uploaded, the option in `until_uploaded` is served in its place.

Shoulders is on the same map with no list yet ("Working on that !!!"), so Level 1
shows it as "Coming soon".

Feet & Ankles has no exercises yet: none of the 20 filmed exercises is for the
feet or ankles. Its options are empty lists, so the app shows the area as
"Coming soon" until Félix films them; adding their orders here turns it on with
no app update.

Premium: Level 1 is free for everyone. Levels 2 and 3 need Premium (LEVEL_PREMIUM).
Any option that uses a premium exercise is locked for a caller who cannot open
that exercise, the same exercise_unlocked() rule as everywhere else.

STATUS: the levels, areas and exercise lists are Claude's DRAFTS from the existing
20 exercises (Level 1 Hips 5 min follows Sandy's mockup). Félix to confirm.
"""

from __future__ import annotations

from typing import Callable, Optional, Union

import flex_clips

STEP_SECONDS = 60

Step = Union[int, tuple, str]

LEVELS = [
    {
        "level": 1,
        "name_en": "Beginner", "name_es": "Principiante",
        "premium": False,
        "areas": {
            # Sandy's map of 2026-12-16, in her order.
            "hips": {5: ["anteversion", "low-lunge-1", "low-lunge-2", "high-lunge-1", "high-lunge-2"],
                     10: ["hip-rotation", "hip-circles-1", "hip-circles-2", "low-lunge-1", "low-lunge-2",
                          "high-lunge-1", "high-lunge-2", "battement-1", "battement-2", "wall-opening"]},
            "shoulders": {5: []},
            "feet-ankles": {5: [], 10: []},
            "hamstrings": {5: [1, 10, (11, "right"), (11, "left"), 7],
                           # No exercise twice in one option (Brig, 2026-12-09).
                           10: [1, 10, (11, "right"), (11, "left"), (5, "right"), (5, "left"),
                                7, (12, "right"), (12, "left"), 14]},
        },
        "until_uploaded": {
            # Sandy's mockup of 2026-12-02: Pelvic Tilts, Hip Circles, Knee to
            # Shoulder, Back Extension to the Side, Glute Kick.
            "hips": {5: [1, 2, 4, 3, 6],
                     10: [1, (2, "right"), (2, "left"), (4, "right"), (4, "left"),
                          (3, "right"), (3, "left"), (6, "right"), (6, "left"), 10]},
        },
    },
    {
        "level": 2,
        "name_en": "Intermediate", "name_es": "Intermedio",
        "premium": True,
        "areas": {
            "hips": {5: [2, (12, "right"), (12, "left"), (13, "right"), (13, "left")],
                     10: [2, (3, "right"), (3, "left"), (12, "right"), (12, "left"),
                          (13, "right"), (13, "left"), (15, "right"), (15, "left"), 18]},
            "feet-ankles": {5: [], 10: []},
            "hamstrings": {5: [10, (5, "right"), (5, "left"), 16, 14],
                           10: [10, (11, "right"), (11, "left"), (5, "right"), (5, "left"),
                                (17, "right"), (17, "left"), 16, 8, 14]},
        },
    },
    {
        "level": 3,
        "name_en": "Advanced", "name_es": "Avanzado",
        "premium": True,
        "areas": {
            "hips": {5: [(19, "right"), (19, "left"), (15, "right"), (15, "left"), 14],
                     10: [2, (6, "right"), (6, "left"), (19, "right"), (19, "left"),
                          (13, "right"), (13, "left"), (15, "right"), (15, "left"), 14]},
            "feet-ankles": {5: [], 10: []},
            "hamstrings": {5: [9, (17, "right"), (17, "left"), 14, 20],
                           10: [9, (8, "right"), (8, "left"), (17, "right"), (17, "left"),
                                (11, "right"), (11, "left"), 16, 14, 20]},
        },
    },
]

AREAS = [
    {"slug": "hips", "icon": "🧘",
     "name_en": "Hips", "name_es": "Caderas",
     "description_en": "Build mobility and flexibility.",
     "description_es": "Gana movilidad y flexibilidad."},
    {"slug": "shoulders", "icon": "🙆",
     "name_en": "Shoulders", "name_es": "Hombros",
     "description_en": "Release your shoulders and upper back.",
     "description_es": "Suelta tus hombros y la parte alta de la espalda."},
    {"slug": "feet-ankles", "icon": "🦶",
     "name_en": "Feet & Ankles", "name_es": "Pies y tobillos",
     "description_en": "Improve balance and range of motion.",
     "description_es": "Mejora el equilibrio y el rango de movimiento."},
    {"slug": "hamstrings", "icon": "🦵",
     "name_en": "Hamstrings", "name_es": "Isquiotibiales",
     "description_en": "Increase flexibility and reduce tension.",
     "description_es": "Aumenta la flexibilidad y reduce la tensión."},
]

DURATIONS = (5, 10)


def _parse(step: Union[int, tuple]) -> tuple:
    return (step, None) if isinstance(step, int) else (step[0], step[1])


def flex_view(
    by_order: dict,
    serialise: Callable[[object], dict],
    is_unlocked: Callable[[object], bool],
    has_premium: bool,
) -> dict:
    """The `flex_program` block of GET /guided."""
    levels = []
    for lvl in LEVELS:
        level_open = has_premium or not lvl["premium"]
        areas = []
        for area in AREAS:
            if area["slug"] not in lvl["areas"]:
                continue
            options = []
            for minutes in DURATIONS:
                steps = lvl["areas"][area["slug"]].get(minutes, [])
                if any(isinstance(s, str) and not flex_clips.ready(s) for s in steps):
                    steps = lvl.get("until_uploaded", {}).get(area["slug"], {}).get(minutes, [])
                option = _option(steps, level_open, by_order, serialise, is_unlocked)
                if option is None:
                    continue
                option["minutes"] = minutes
                option["premium"] = option["premium"] or lvl["premium"]
                option["unlocked"] = option["unlocked"] and level_open
                options.append(option)
            areas.append({
                "slug": area["slug"],
                "icon": area["icon"],
                **{f"{k}_{lang}": area[f"{k}_{lang}"] for k in ("name", "description") for lang in ("en", "es")},
                "options": options,
            })
        levels.append({
            "level": lvl["level"],
            "name_en": lvl["name_en"], "name_es": lvl["name_es"],
            "premium": lvl["premium"],
            "unlocked": level_open,
            "areas": areas,
        })
    return {
        "name_en": "Flexibility Routine", "name_es": "Rutina de flexibilidad",
        "subtitle_en": "Choose your goal and duration.", "subtitle_es": "Elige tu objetivo y la duración.",
        "levels": levels,
    }


def _option(steps: list, level_open: bool, by_order: dict, serialise, is_unlocked) -> Optional[dict]:
    """A playable option, or None when an exercise is missing from the database.
    An area with no exercises yet returns no options ("Coming soon")."""
    if not steps:
        return None
    built, premium, unlocked = [], False, True
    for step in steps:
        if isinstance(step, str):
            built.append(flex_clips.step(step, level_open))
            continue
        order, side = _parse(step)
        row = by_order.get(order)
        if row is None:
            return None
        premium = premium or getattr(row, "tier", "free") == "premium"
        unlocked = unlocked and is_unlocked(row)
        built.append({"exercise": serialise(row), "duration_s": STEP_SECONDS, "side": side})
    return {
        "category": "flexibility",
        "intro_playback_id": None,
        "duration_s": sum(s["duration_s"] for s in built),
        "exercise_count": len(built),
        "premium": premium,
        "unlocked": unlocked,
        "steps": built,
    }
