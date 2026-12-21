"""Deterministic MITNC-AA calendar-context reference helper.

Hashes explicitly supplied, already-converted Chinese calendar data.
Does not perform lunar conversion, issue certificates, sign data, or
provide cryptographic authentication. Production use requires reviewed
calendar data and a standardized signature implementation.
"""
import hashlib
import json
import re
from datetime import datetime, timezone, timedelta

UTC8 = timezone(timedelta(hours=8), name="UTC+08:00")
SCHEMA = "mitncaa-calendar-context/0.1"
PI4_PUBLIC_PARAMETER = "97.409091034002437236440332688705111"
STEMS = set("甲乙丙丁戊己庚辛壬癸")
BRANCHES = set("子丑寅卯辰巳午未申酉戌亥")
TRIGRAMS = set("乾兑离震巽坎艮坤")


def _cycle(value, field):
    if not isinstance(value, str) or len(value) != 2 or value[0] not in STEMS or value[1] not in BRANCHES:
        raise ValueError(field + " must be a valid stem-branch pair")
    return value


def build_calendar_context(*, instant, lunar_date, year_ganzhi, month_ganzhi,
                           day_ganzhi, hour_ganzhi, hour_branch, trigram,
                           calendar_profile, dataset_sha384):
    parsed = datetime.fromisoformat(instant.replace("Z", "+00:00"))
    if parsed.tzinfo is None:
        raise ValueError("instant must include an explicit timezone offset")
    utc = parsed.astimezone(timezone.utc)
    local = utc.astimezone(UTC8)
    if not re.fullmatch(r"[0-9a-f]{96}", dataset_sha384):
        raise ValueError("dataset_sha384 must be 96 lowercase SHA-384 hex characters")
    if not calendar_profile or not lunar_date:
        raise ValueError("calendar_profile and lunar_date are required")
    if hour_branch not in BRANCHES or trigram not in TRIGRAMS:
        raise ValueError("invalid hour branch or trigram")
    payload = {
        "schema": SCHEMA,
        "instant_utc": utc.isoformat().replace("+00:00", "Z"),
        "instant_utc8": local.isoformat(),
        "lunar_date": lunar_date,
        "year_ganzhi": _cycle(year_ganzhi, "year_ganzhi"),
        "month_ganzhi": _cycle(month_ganzhi, "month_ganzhi"),
        "day_ganzhi": _cycle(day_ganzhi, "day_ganzhi"),
        "hour_ganzhi": _cycle(hour_ganzhi, "hour_ganzhi"),
        "hour_branch": hour_branch,
        "trigram": trigram,
        "calendar_profile": calendar_profile,
        "dataset_sha384": dataset_sha384,
        "pi4_public_parameter": PI4_PUBLIC_PARAMETER,
    }
    canonical = json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return {"payload": payload, "context_sha384": hashlib.sha384(canonical).hexdigest()}
