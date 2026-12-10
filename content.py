"""Content tiering, grandfathering, and Mux signed playback.

The model, per Sandy's decision of 2026-09-18:

- Every exercise carries a `tier`: "free" or "premium".
- Exercises that shipped in v1.0 are flagged `in_v1_library`. Devices that were
  already using the app before v1.1 keep ALL of those permanently, whatever their
  tier — "they should keep access to the content that was available to them when
  they joined."
- New users get only `tier == "free"` exercises until they subscribe.
- New filmed content is `tier == "premium"` and is NOT in the v1 library, so
  grandfathered users do not get it for free.

Locked exercises are still returned by the API so the app can show them with a
lock badge — people pay for what they can see — but their video identifiers are
stripped, so a locked row never leaks a playable URL.

Video lives in two places and that is deliberate:
- The original 14 stay on unlisted YouTube. v1.0 is live and reads
  `youtube_video_id` from `/today`; removing it would break video for every
  phone in the field. They are free content anyway, so signing them buys nothing.
- New premium content is on Mux with **signed** playback. A leaked URL expires in
  minutes instead of never.

Environment variables
---------------------
  MUX_SIGNING_KEY_ID        Mux signing key id
  MUX_SIGNING_KEY_PRIVATE   the base64-encoded RSA private key Mux gave you
  MUX_TOKEN_TTL_SECONDS     optional, default 600
"""

import base64
import logging
import os
import time
from datetime import datetime, timezone
from typing import Optional

from sqlalchemy import Column, String, DateTime
from sqlalchemy.orm import Session

from models import Base, engine

log = logging.getLogger("content")

TIER_FREE = "free"
TIER_PREMIUM = "premium"

MUX_SIGNING_KEY_ID = os.getenv("MUX_SIGNING_KEY_ID", "").strip()
MUX_SIGNING_KEY_PRIVATE = os.getenv("MUX_SIGNING_KEY_PRIVATE", "").strip()
MUX_TOKEN_TTL = int(os.getenv("MUX_TOKEN_TTL_SECONDS", "600"))

MUX_STREAM_BASE = "https://stream.mux.com"
MUX_IMAGE_BASE = "https://image.mux.com"

# A device may only claim grandfathered status if it can show practice history
# older than this. The paywall arrives with v1.1 in October 2026, so a practice
# date before this can only have been recorded by a v1.0 build: every pre-v1.1
# device qualifies. Must match V1_CUTOFF in the app's src/utils/subscription.ts.
V1_CUTOFF = datetime(2026, 10, 31, tzinfo=timezone.utc)


# --------------------------------------------------------------------------- #
# Grandfathered devices
# --------------------------------------------------------------------------- #

class LegacyDevice(Base):
    """A device that was using the app before v1.1 and keeps the v1 library."""

    __tablename__ = "legacy_devices"

    app_user_id = Column(String(191), primary_key=True)
    claimed_at = Column(DateTime(timezone=True), nullable=False)
    earliest_practice = Column(DateTime(timezone=True), nullable=True)


Base.metadata.create_all(engine)


def _parse_iso(value: Optional[str]) -> Optional[datetime]:
    if not value:
        return None
    try:
        dt = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    except ValueError:
        return None
    return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)


def is_grandfathered(db: Session, app_user_id: Optional[str]) -> bool:
    if not app_user_id:
        return False
    return db.get(LegacyDevice, app_user_id) is not None


def claim_legacy(db: Session, app_user_id: str, earliest_practice_iso: Optional[str]) -> dict:
    """Record a device as pre-v1.1, on the strength of its own practice history.

    Honest limitation: v1.0 never sent a device id, so the server has no record
    of who existed before v1.1 — the client's claim is the only evidence there is.
    It is accepted once and then fixed, and the claimed date must predate the
    cutoff. Someone determined could forge it; the exposure is one free library
    on one device, which is not worth defending against harder than this.
    """
    existing = db.get(LegacyDevice, app_user_id)
    if existing is not None:
        return {"granted": True, "already_claimed": True}

    earliest = _parse_iso(earliest_practice_iso)
    if earliest is None or earliest >= V1_CUTOFF:
        return {"granted": False, "already_claimed": False}

    db.add(
        LegacyDevice(
            app_user_id=app_user_id,
            claimed_at=datetime.now(timezone.utc),
            earliest_practice=earliest,
        )
    )
    db.commit()
    log.info("Granted legacy access to %s (earliest practice %s)", app_user_id, earliest)
    return {"granted": True, "already_claimed": False}


# --------------------------------------------------------------------------- #
# Who may see what
# --------------------------------------------------------------------------- #

def effective_tier(exercise) -> str:
    """The tier to enforce. A missing tier is free only for the original v1.0
    library; on anything else it is premium, so content fails closed."""
    if exercise.tier:
        return exercise.tier
    return TIER_FREE if getattr(exercise, "in_v1_library", False) else TIER_PREMIUM


def is_new_premium(exercise) -> bool:
    """Premium content that did NOT ship in v1.0 — Sandy's new filmed videos."""
    return effective_tier(exercise) == TIER_PREMIUM and not getattr(
        exercise, "in_v1_library", False
    )


def visible_to(exercise, api_version: int) -> bool:
    """Whether this exercise appears in lists for this client at all.

    v1.0 builds (no X-MWP-Api header) only ever see the original library. They
    cannot play Mux video or render a lock, so showing them new premium rows
    would hand out Sandy's new instructions for free next to an empty player.
    """
    return bool(getattr(exercise, "in_v1_library", False)) or api_version >= 2


def exercise_unlocked(exercise, *, gated: bool, premium: bool, grandfathered: bool) -> bool:
    """Whether this caller may actually open this exercise.

    New premium content needs a verified subscription, full stop. `gated` is
    decided by a header the client chooses to send, so it cannot be what
    protects paid video: a request that simply omits X-MWP-Api would otherwise
    get a signed URL. The SUBSCRIPTIONS_ENABLED kill switch does not open it
    either — it can switch gating off for the original library, not give away
    what is being sold. (During a RevenueCat outage, entitlements.py's grace
    period keeps recent subscribers `premium`.)

    For everything else, `gated` False (v1.0 clients, or the kill switch off)
    means open, exactly as before.
    """
    if is_new_premium(exercise):
        return bool(gated and premium)
    if not gated:
        return True
    if effective_tier(exercise) == TIER_FREE:
        return True
    if premium:
        return True
    # Grandfathered devices keep everything that shipped in v1.0, tier regardless.
    return bool(grandfathered and getattr(exercise, "in_v1_library", False))


def _timer_seconds(order) -> int:
    from guided import STEP_SECONDS  # local import: guided imports paths, which imports models

    return STEP_SECONDS.get(order, 60)


def public_exercise(exercise, unlocked: bool) -> dict:
    """Serialise an exercise, stripping video identifiers when it is locked."""
    data = {
        "id": exercise.id,
        "category": exercise.category,
        "order": exercise.order,
        "name_en": exercise.name_en,
        "name_es": exercise.name_es,
        "description_en": exercise.description_en,
        "description_es": exercise.description_es,
        "reps_or_time_en": exercise.reps_or_time_en,
        "reps_or_time_es": exercise.reps_or_time_es,
        # Seconds on the timer when the exercise is started on its own (2026-12-09:
        # every exercise has a timer). Same table as the guided routines.
        "timer_s": _timer_seconds(exercise.order),
        "tips_en": exercise.tips_en,
        "tips_es": exercise.tips_es,
        "youtube_video_id": exercise.youtube_video_id,
        "mux_playback_id": getattr(exercise, "mux_playback_id", None),
        "paths": exercise.paths,
        # Sandy ruled the "why this works" notes free for everyone, so they are
        # deliberately NOT stripped on locked rows — they are the shop window.
        "neuro_tag": exercise.neuro_tag,
        "neuro_why_en": exercise.neuro_why_en,
        "neuro_why_es": exercise.neuro_why_es,
        "tier": effective_tier(exercise),
        "unlocked": unlocked,
    }
    if not unlocked:
        data["youtube_video_id"] = None
        data["mux_playback_id"] = None
    return data


# --------------------------------------------------------------------------- #
# Mux signed playback
# --------------------------------------------------------------------------- #

MUX_CONFIGURED = bool(MUX_SIGNING_KEY_ID and MUX_SIGNING_KEY_PRIVATE)


def _private_key_pem() -> bytes:
    """Mux hands you the RSA private key base64-encoded. Accept either form."""
    raw = MUX_SIGNING_KEY_PRIVATE
    if "BEGIN" in raw:
        return raw.encode()
    return base64.b64decode(raw)


def sign_playback(playback_id: str, audience: str = "v", ttl: Optional[int] = None) -> Optional[str]:
    """Mint a short-lived RS256 JWT for one Mux playback id.

    Claims per Mux's spec: sub = playback id, aud = "v" for video or "t" for
    thumbnails, exp = unix expiry, kid = signing key id.
    """
    if not MUX_CONFIGURED:
        return None
    try:
        import jwt  # pyjwt[crypto]
    except ImportError:
        log.error("pyjwt[crypto] is not installed — cannot sign Mux playback")
        return None

    try:
        return jwt.encode(
            {
                "sub": playback_id,
                "aud": audience,
                "exp": int(time.time()) + (ttl or MUX_TOKEN_TTL),
                "kid": MUX_SIGNING_KEY_ID,
            },
            _private_key_pem(),
            algorithm="RS256",
            headers={"kid": MUX_SIGNING_KEY_ID},
        )
    except Exception as exc:
        log.error("Mux token signing failed: %s", exc)
        return None


def playback_urls(playback_id: str, ttl: Optional[int] = None) -> Optional[dict]:
    """Signed HLS + thumbnail URLs for a Mux asset, or None if unsigned."""
    video_token = sign_playback(playback_id, "v", ttl)
    if video_token is None:
        return None
    thumb_token = sign_playback(playback_id, "t", ttl)
    return {
        "hls_url": f"{MUX_STREAM_BASE}/{playback_id}.m3u8?token={video_token}",
        "thumbnail_url": f"{MUX_IMAGE_BASE}/{playback_id}/thumbnail.jpg?token={thumb_token}",
        "expires_in": ttl or MUX_TOKEN_TTL,
    }
