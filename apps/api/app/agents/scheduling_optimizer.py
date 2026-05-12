"""Scheduling Optimizer — recommends best posting times per platform.

MVP: heuristic by industry + AU timezone. Replaced with audience-data model in v2.
"""
from __future__ import annotations
from datetime import datetime, time, timedelta
from zoneinfo import ZoneInfo

AEST = ZoneInfo("Australia/Sydney")

DEFAULTS = {
    "restaurant": [(time(11, 30), time(18, 30))],
    "cafe": [(time(7, 30), time(10, 0)), (time(14, 0), time(15, 0))],
    "real_estate": [(time(8, 0), time(9, 0)), (time(18, 0), time(20, 0))],
    "gym": [(time(6, 0), time(7, 30)), (time(17, 30), time(19, 30))],
    "retail": [(time(12, 0), time(13, 0)), (time(19, 0), time(21, 0))],
}


def recommend_slots(industry: str | None, days: int = 14, per_day: int = 1) -> list[datetime]:
    bands = DEFAULTS.get((industry or "").lower(), [(time(18, 0), time(20, 0))])
    now = datetime.now(AEST)
    slots: list[datetime] = []
    for d in range(1, days + 1):
        day = (now + timedelta(days=d)).date()
        for i in range(per_day):
            band = bands[i % len(bands)]
            mid = datetime.combine(day, band[0], tzinfo=AEST) + (datetime.combine(day, band[1], tzinfo=AEST) - datetime.combine(day, band[0], tzinfo=AEST)) / 2
            slots.append(mid)
    return slots
