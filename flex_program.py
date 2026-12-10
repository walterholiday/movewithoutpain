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

STEP_SECONDS = 60

Step = Union[int, tuple]

LEVELS = [
    {
        "level": 1,
        "name_en": "Beginner", "name_es": "Principiante",
        "premium": False,
        "areas": {
            # Sandy's mockup: Pelvic Tilts, Hip Circles, Knee to Shoulder,
            # Back Extension to the Side, Glute Kick.
            "hips": {5: [1, 2, 4, 3, 6],
                     10: [1, (2, "right"), (2, "left"), (4, "right"), (4, "left"),
                          (3, "right"), (3, "left"), (6, "right"), (6, "left"), 10]},
            "feet-ankles": {5: [], 10: []},
            "hamstrings": {5: [1, 10, (11, "right"), (11, "left"), 7],
                           # No exercise twice in one option (Brig, 2026-12-09).
                           10: [1, 10, (11, "right"), (11, "left"), (5, "right"), (5, "left"),
                                7, (12, "right"), (12, "left"), 14]},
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


def _parse(step: Step) -> tuple:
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
            options = []
            for minutes in DURATIONS:
                option = _option(lvl["areas"].get(area["slug"], {}).get(minutes, []),
                                 by_order, serialise, is_unlocked)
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


def _option(steps: list, by_order: dict, serialise, is_unlocked) -> Optional[dict]:
    """A playable option, or None when an exercise is missing from the database.
    An area with no exercises yet returns no options ("Coming soon")."""
    if not steps:
        return None
    parsed = [_parse(s) for s in steps]
    rows = [by_order.get(n) for n, _ in parsed]
    if any(r is None for r in rows):
        return None
    return {
        "category": "flexibility",
        "intro_playback_id": None,
        "duration_s": STEP_SECONDS * len(rows),
        "exercise_count": len(rows),
        "premium": any(getattr(r, "tier", "free") == "premium" for r in rows),
        "unlocked": all(is_unlocked(r) for r in rows),
        "steps": [
            {"exercise": serialise(r), "duration_s": STEP_SECONDS, "side": side}
            for (_, side), r in zip(parsed, rows)
        ],
    }
