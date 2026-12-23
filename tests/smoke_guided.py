"""Smoke test for GET /guided and the Coach safety note (FastAPI TestClient + SQLite).

    python3 tests/smoke_guided.py      (from the repo root; needs requirements.txt minus psycopg2)
"""
import os
import sys
import tempfile

db_file = os.path.join(tempfile.mkdtemp(), "smoke.db")
os.environ["DATABASE_URL"] = f"sqlite:///{db_file}"
os.environ.setdefault("SUBSCRIPTIONS_ENABLED", "true")
os.environ.pop("DEEPSEEK_API_KEY", None)
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fastapi.testclient import TestClient  # noqa: E402

import models  # noqa: E402

models.Base.metadata.create_all(models.engine)
import main  # noqa: E402
import coach_safety  # noqa: E402

failures = []


def check(name, cond):
    print(("PASS " if cond else "FAIL ") + name)
    if not cond:
        failures.append(name)


import flex_clips as fc  # noqa: E402

# Start with none of Félix's Flexibility clips uploaded, whatever is committed.
fc.FLEX_PLAYBACK_IDS.clear()

with TestClient(main.app) as client:
    free = {"X-Device-Id": "smoke-device-1", "X-MWP-Api": "5"}
    r = client.get("/guided", headers=free)
    check("/guided 200", r.status_code == 200)
    g = r.json()
    cats = {c["slug"]: c for c in g["categories"]}
    check("three categories in order", [c["slug"] for c in g["categories"]] == ["mobility", "flexibility", "strength"])
    check("flexibility lists 'stretches'", cats["flexibility"]["exercise_category"] == "stretches")
    routines = {r["slug"]: r for c in g["categories"] for r in c["routines"]}
    check("eight routines", len(routines) == 8)
    orders = lambda r: [s["exercise"]["order"] for s in r["steps"]]
    check("Hip Mobility = 1,2,3,4", orders(routines["hip-mobility"]) == [1, 2, 3, 4])
    check("General Mobility = 5,6,17", orders(routines["general-mobility"]) == [5, 6, 17])
    check("Hip Flexibility = 10,12,13,19", orders(routines["hip-flexibility"]) == [10, 12, 13, 19])
    check("Hip Opening = 14,15,18", orders(routines["hip-opening"]) == [14, 15, 18])
    check("Hamstrings = 11,16,20", orders(routines["hamstrings"]) == [11, 16, 20])
    check("Glute Strength = 7,8,9", orders(routines["glute-strength"]) == [7, 8, 9])
    # Sandy, 2026-12-16: two hip lists on Flexibility, beside the routines above.
    flex_slugs = [r["slug"] for r in cats["flexibility"]["routines"]]
    check("new hip routines lead Flexibility level 1",
          flex_slugs[:2] == ["hips-5", "hips-10"] and routines["hips-5"]["level"] == 1)
    check("new hip routines are not on Mobility",
          "hips-5" not in [r["slug"] for r in cats["mobility"]["routines"]]
          and "hips-10" not in [r["slug"] for r in cats["mobility"]["routines"]])
    def step_names(routine):
        return [(s["exercise"]["name_en"], s.get("part"), s["duration_s"]) for s in routine["steps"]]
    check("hips 5 min order and 60s steps", step_names(routines["hips-5"]) == [
        ("Rotation & Anteversion", None, 60),
        ("Low Lunge", "1", 60),
        ("Low Lunge", "2", 60),
        ("High Lunge", "1", 60),
        ("High Lunge", "2", 60),
    ])
    check("hips 10 min order and 60s steps", step_names(routines["hips-10"]) == [
        ("Hip Rotation", None, 60),
        ("Hip Circles", "1", 60),
        ("Hip Circles", "2", 60),
        ("Low Lunge", "1", 60),
        ("Low Lunge", "2", 60),
        ("High Lunge", "1", 60),
        ("High Lunge", "2", 60),
        ("Lying Leg Raise (Battement)", "1", 60),
        ("Lying Leg Raise (Battement)", "2", 60),
        ("Wall Hip Opening", None, 60),
    ])
    check("hips 5 is 5 min, hips 10 is 10 min, no intro",
          routines["hips-5"]["duration_s"] == 300 and routines["hips-5"]["exercise_count"] == 5
          and routines["hips-10"]["duration_s"] == 600 and routines["hips-10"]["exercise_count"] == 10
          and routines["hips-5"]["intro_playback_id"] is None
          and routines["hips-10"]["intro_playback_id"] is None)
    check("new hip steps have positive durations",
          all(s["duration_s"] > 0 for s in routines["hips-5"]["steps"] + routines["hips-10"]["steps"])
          and routines["hips-5"]["duration_s"] > 0 and routines["hips-10"]["duration_s"] > 0)
    baja1 = routines["hips-5"]["steps"][1]["exercise"]
    baja2 = routines["hips-5"]["steps"][2]["exercise"]
    rota = routines["hips-10"]["steps"][0]["exercise"]
    check("Estocada baja 1 and 2 reuse mobility clips 9008 and 9009",
          baja1["id"] == 9008 and baja2["id"] == 9009
          and baja1["name_es"] == "Estocada baja" and baja2["name_es"] == "Estocada baja"
          and baja1["video_status"] == "ready" and baja1["hls_url"]
          and baja1["hls_url"].startswith("https://stream.mux.com/") and baja1["hls_url"].endswith(".m3u8")
          and baja2["hls_url"].startswith("https://stream.mux.com/"))
    check("Rotación de cadera reuses mobility clip 9001",
          rota["id"] == 9001 and rota["name_es"] == "Rotación de cadera" and rota["video_status"] == "ready"
          and rota["hls_url"].startswith("https://stream.mux.com/"))
    pending = [s["exercise"] for s in routines["hips-5"]["steps"] + routines["hips-10"]["steps"]
               if s["exercise"]["id"] not in (9001, 9008, 9009)]
    check("steps without a video are marked placeholders and not playable urls",
          len(pending) == 3 + 7 and all(
              e["video_status"] == "placeholder" and e["hls_url"] is None
              and e["youtube_video_id"] is None and e["mux_playback_id"] is None
              and e["unlocked"] is True and e["video_file"]
              for e in pending))
    check("Spanish titles for the new first and last steps",
          routines["hips-5"]["steps"][0]["exercise"]["name_es"] == "Rotación-Anteversión"
          and routines["hips-10"]["steps"][-1]["exercise"]["name_es"] == "Apertura en la pared"
          and routines["hips-5"]["name_es"] == "Caderas · 5 min"
          and routines["hips-10"]["name_es"] == "Caderas · 10 min")
    check("free routine unlocked for non-subscriber", routines["hip-mobility"]["unlocked"] is True)
    check("routine with premium exercise locked for non-subscriber",
          routines["general-mobility"]["unlocked"] is False and routines["general-mobility"]["premium"] is True)
    locked_step = routines["general-mobility"]["steps"][2]["exercise"]
    check("locked step has no video ids", not locked_step.get("mux_playback_id") and not locked_step.get("youtube_video_id"))
    check("intro attached to mobility routines", bool(routines["hip-mobility"]["intro_playback_id"]))
    check("duration includes intro", routines["hip-mobility"]["duration_s"] == 60 + 60 + 90 + 90 + 90)
    days = g["free_week"]["days"]
    check("free week has 7 days", [d["day"] for d in days] == list(range(1, 8)))
    check("7 different sessions", len({tuple(orders(d)) for d in days}) == 7)
    check("all free-week days unlocked and free", all(d["unlocked"] and not d["premium"] for d in days))
    check("weekly schedule has 7 entries", len(g["weekly_schedule"]) == 7)
    # 2026-12-09 (Brig): Levels 1-3 everywhere, Hip Mobility under Flexibility.
    check("Hip Mobility is in Flexibility", routines["hip-mobility"]["category"] == "flexibility"
          and "hip-mobility" in [r["slug"] for r in cats["flexibility"]["routines"]])
    check("every category has levels 1-3, only level 1 free",
          all([(l["level"], l["premium"]) for l in c["levels"]] == [(1, False), (2, True), (3, True)] for c in g["categories"]))
    check("levels 2-3 locked for non-subscriber", all(not l["unlocked"] for c in g["categories"] for l in c["levels"][1:]))
    check("level 1 routines free and unlocked",
          all(r["unlocked"] and not r["premium"] for r in routines.values() if r["level"] == 1))
    check("level 2+ routines premium and locked for non-subscriber",
          all(r["premium"] and not r["unlocked"] for r in routines.values() if r["level"] > 1))
    check("first week renamed", g["free_week"]["name_en"] == "Your first week")
    t = client.get("/today", headers=free).json()
    check("/today exercises carry a timer", all(isinstance(e.get("timer_s"), int) and e["timer_s"] > 0 for e in t["exercises"]))
    fp = g["flex_program"]
    check("flex: three levels", [l["level"] for l in fp["levels"]] == [1, 2, 3])
    l1 = {a["slug"]: a for a in fp["levels"][0]["areas"]}
    check("flex: level 1 areas", list(l1) == ["hips", "shoulders", "feet-ankles", "hamstrings"])
    check("flex: shoulders coming soon, level 1 only", l1["shoulders"]["options"] == []
          and all("shoulders" not in [a["slug"] for a in l["areas"]] for l in fp["levels"][1:]))
    check("flex: feet & ankles has no options yet", l1["feet-ankles"]["options"] == [])
    hips5 = l1["hips"]["options"][0]
    check("flex: hips 5 min = 1,2,4,3,6 until the clips are uploaded", hips5["minutes"] == 5 and orders(hips5) == [1, 2, 4, 3, 6])
    check("flex: every step 60 s", all(s["duration_s"] == 60 for s in hips5["steps"]))
    hips10 = l1["hips"]["options"][1]
    check("flex: hips 10 min has 10 steps", hips10["minutes"] == 10 and len(hips10["steps"]) == 10 and hips10["duration_s"] == 600)
    check("flex: sides carried", hips10["steps"][1]["side"] == "right" and hips10["steps"][2]["side"] == "left")
    check("flex: level 1 free and unlocked", all(o["unlocked"] and not o["premium"] for a in l1.values() for o in a["options"]))
    check("flex: levels 2-3 locked for non-subscriber",
          all(not l["unlocked"] and all(not o["unlocked"] for a in l["areas"] for o in a["options"]) for l in fp["levels"][1:]))
    every = [o for l in fp["levels"] for a in l["areas"] for o in a["options"]]
    check("flex: 12 options (hips + hamstrings x 2 x 3 levels)", len(every) == 12)
    check("flex: 5 min = 5 steps, 10 min = 10 steps", all(len(o["steps"]) == o["minutes"] for o in every))
    check("flex: no exercise twice in one option",
          all(len({(st["exercise"]["order"], st["side"]) for st in o["steps"]}) == len(o["steps"]) for o in every))
    # Sandy's map (2026-12-16): Level 1 Hips switches to Félix's clips once they are on Mux.
    new_clips = [k for k, c in fc.CLIPS.items() if "file" in c]
    check("flex clips: five to upload, six reused", len(new_clips) == 5 and len(fc.CLIPS) == 11)

    def flex_hips(headers=free):
        view = client.get("/guided", headers=headers).json()["flex_program"]
        return {o["minutes"]: o for o in view["levels"][0]["areas"][0]["options"]}

    def clip_keys(o):
        return [list(fc.CLIPS)[s["exercise"]["id"] - fc._ID_BASE] for s in o["steps"]]

    for k in ("high-lunge-1", "high-lunge-2"):
        fc.FLEX_PLAYBACK_IDS[k] = {"id": f"pid-{k}", "seconds": 66}
    partial = flex_hips()
    check("flex clips: 5 min switches on its own, 10 min waits for its clips",
          clip_keys(partial[5]) == ["anteversion", "low-lunge-1", "low-lunge-2", "high-lunge-1", "high-lunge-2"]
          and orders(partial[10])[0] == 1)
    fc.FLEX_PLAYBACK_IDS.update({k: {"id": f"pid-{k}", "seconds": 66} for k in new_clips})
    full = flex_hips()
    check("flex clips: 10 min in Sandy's order", clip_keys(full[10]) == [
        "hip-rotation", "hip-circles-1", "hip-circles-2", "low-lunge-1", "low-lunge-2",
        "high-lunge-1", "high-lunge-2", "battement-1", "battement-2", "wall-opening"])
    check("flex clips: every step has its own stream",
          all(len({s["exercise"]["hls_url"] for s in o["steps"]}) == o["minutes"] for o in full.values()))
    check("flex clips: step = clip length",
          [s["duration_s"] for s in full[5]["steps"]] == [110, 65, 64, 66, 66] and full[5]["duration_s"] == 371)
    fc.FLEX_PLAYBACK_IDS["battement-1"]["seconds"] = 31
    check("flex clips: a short clip loops to one minute", flex_hips()[10]["steps"][7]["duration_s"] == 60)
    check("flex clips: circles named after the hip, parts 1 and 2",
          [(s["exercise"]["name_en"], s["part"]) for s in full[10]["steps"][1:3]] == [("Hip Circles", "1"), ("Hip Circles", "2")])
    check("flex clips: free and unlocked", all(o["unlocked"] and not o["premium"] for o in full.values()))
    check("flex clips: stream withheld when locked", fc.step("high-lunge-1", False)["exercise"]["hls_url"] is None)
    fc.FLEX_PLAYBACK_IDS.clear()
    check("daily_pacing reported", isinstance(g["daily_pacing"], bool))
    # Mobility Routine (Sandy, 2026-12-04): hidden options until the clips are on Mux.
    import mobility_program as mp
    saved = dict(mp.MOBILITY_PLAYBACK_IDS)
    mp.MOBILITY_PLAYBACK_IDS.clear()
    m0 = client.get("/guided", headers=free).json()["mobility_program"]
    check("mobility: one level, areas hips + shoulders",
          len(m0["levels"]) == 1 and [a["slug"] for a in m0["levels"][0]["areas"]] == ["hips", "shoulders"])
    check("mobility: no options before upload", all(not a["options"] for a in m0["levels"][0]["areas"]))
    mp.MOBILITY_PLAYBACK_IDS.update({k: f"pid-{k}" for k in mp.CLIPS})
    m1 = client.get("/guided", headers=free).json()["mobility_program"]
    ma = {a["slug"]: a for a in m1["levels"][0]["areas"]}
    check("mobility: hips 5 and 10", [o["minutes"] for o in ma["hips"]["options"]] == [5, 10])
    check("mobility: shoulders coming soon", ma["shoulders"]["options"] == [])
    h5, h10 = ma["hips"]["options"]
    check("mobility: 5 min = 5 clips, 10 min = 10 clips", len(h5["steps"]) == 5 and len(h10["steps"]) == 10)
    check("mobility: first clip Anteversion", h5["steps"][0]["exercise"]["name_en"].startswith("Pelvic Tilts"))
    check("mobility: hls url per step", all(s["exercise"]["hls_url"].startswith("https://stream.mux.com/pid-") for s in h10["steps"]))
    check("mobility: free and unlocked", h5["unlocked"] and not h5["premium"])
    check("mobility: step = clip length", h5["duration_s"] == sum(s["duration_s"] for s in h5["steps"]) and h5["steps"][0]["duration_s"] == 110)
    check("mobility: parts 1/2", [s["part"] for s in h5["steps"]][3:] == ["1", "2"])
    check("mobility: ids unique within option", len({s["exercise"]["id"] for s in h10["steps"]}) == 10)
    check("mobility hips 10 min not replaced",
          h10["steps"][-1]["exercise"]["name_en"] == "Deep Hip Flexion"
          and "High Lunge" not in [s["exercise"]["name_en"] for s in h10["steps"]])
    # The new lists stay on /guided when a clip has no playback id yet.
    mp.MOBILITY_PLAYBACK_IDS.clear()
    import flex_hip_routines as fh
    fh.FLEX_HIP_PLAYBACK_IDS.clear()
    held = {r["slug"]: r for c in client.get("/guided", headers=free).json()["categories"] for r in c["routines"]}
    check("hips 5 and 10 still served with no videos uploaded",
          held["hips-5"]["exercise_count"] == 5 and held["hips-10"]["exercise_count"] == 10
          and all(s["exercise"]["video_status"] == "placeholder" and s["exercise"]["hls_url"] is None
                  for s in held["hips-5"]["steps"]))
    fh.FLEX_HIP_PLAYBACK_IDS["high-lunge-1"] = "pid-alta-1"
    filled = {r["slug"]: r for c in client.get("/guided", headers=free).json()["categories"] for r in c["routines"]}
    alta = filled["hips-5"]["steps"][3]["exercise"]
    check("a flex hip playback id turns that step on",
          alta["name_en"] == "High Lunge" and alta["video_status"] == "ready"
          and alta["hls_url"] == "https://stream.mux.com/pid-alta-1.m3u8"
          and filled["hips-5"]["steps"][0]["exercise"]["video_status"] == "placeholder")
    fh.FLEX_HIP_PLAYBACK_IDS.clear()
    mp.MOBILITY_PLAYBACK_IDS.update(saved)

    # Paths/today unchanged for older builds.
    r4 = client.get("/paths", headers={"X-Device-Id": "smoke-device-1", "X-MWP-Api": "4"})
    check("/paths api 4 still 200", r4.status_code == 200)
    r5 = client.get("/paths", headers=free)
    check("/paths api 5 same list as api 4", [p["slug"] for p in r5.json()["paths"]] == [p["slug"] for p in r4.json()["paths"]])
    check("/today still 200", client.get("/today", headers=free).status_code == 200)

# Coach safety
check("pain detected (en)", coach_safety.mentions_pain("My knee hurts when I do lunges"))
check("pain detected (es, accents)", coach_safety.mentions_pain("Tengo una lesión en la cadera"))
check("dolor detected", coach_safety.mentions_pain("me da dolor en la espalda"))
check("no false positive", not coach_safety.mentions_pain("How can I improve hip mobility?"))
out = coach_safety.ensure_safety_note("Try slower breathing.", "es")
check("note appended in Spanish", "fisioterapeuta" in out)
same = coach_safety.ensure_safety_note("Please see a physical therapist first.", "en")
check("no duplicate note", same == "Please see a physical therapist first.")
check("rules in system prompt source", "COACH_SAFETY_RULES" in open(main.__file__).read())

print(f"\n{len(failures)} failure(s)")
sys.exit(1 if failures else 0)
