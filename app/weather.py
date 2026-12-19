from __future__ import annotations

from typing import Any, Optional


_DEMO_CYCLONE_ACTIVE = False


def set_demo_cyclone_warning(active: bool) -> dict[str, Any]:
    global _DEMO_CYCLONE_ACTIVE
    _DEMO_CYCLONE_ACTIVE = active
    return {"cyclone_warning_active": _DEMO_CYCLONE_ACTIVE}


def get_weather_and_warnings(district: str = "South 24 Parganas", flood_prone_fields: Optional[list[str]] = None) -> dict[str, Any]:
    """Return current weather summary and any official cyclone warning for the farmer's area."""
    flood_prone_fields = flood_prone_fields or []
    if _DEMO_CYCLONE_ACTIVE:
        reminder_bn = ""
        if flood_prone_fields:
            joined = ", ".join(flood_prone_fields)
            reminder_bn = f" আপনার আগে প্লাবিত জমি ({joined}) নিয়ে সতর্ক থাকুন।"
        return {
            "district": district,
            "unsafe_weather": True,
            "summary_bn": f"{district} এলাকায় ঘূর্ণিঝড়ের সরকারি সতর্কতা জারি হয়েছে।{reminder_bn} দুর্যোগের সময় মাঠে যাবেন না।",
            "summary_en": f"Official cyclone warning active for {district}. Do not visit fields during unsafe weather.",
            "official_guidance_url": "https://mausam.imd.gov.in/",
            "official_guidance_label_bn": "সরকারি আবহাওয়া সতর্কতা দেখুন (IMD)",
            "temperature_c": 27,
            "rain_chance_pct": 90,
        }

    return {
        "district": district,
        "unsafe_weather": False,
        "summary_bn": f"{district} এলাকায় আজ আবহাওয়া স্বাভাবিক। বিকেলে হালকা মেঘ থাকতে পারে।",
        "summary_en": f"Weather in {district} is normal today. Light clouds expected in the afternoon.",
        "official_guidance_url": "https://mausam.imd.gov.in/",
        "official_guidance_label_bn": "সরকারি আবহাওয়া পূর্বাভাস (IMD)",
        "temperature_c": 31,
        "rain_chance_pct": 20,
    }
