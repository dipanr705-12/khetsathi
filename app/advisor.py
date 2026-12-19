from __future__ import annotations

from typing import Any
from app.models import AdviceResponse, FollowUpOutcome


def generate_problem_advice(
    message_bn: str,
    briefing: dict[str, Any],
    weather: dict[str, Any],
    report_id: str,
) -> AdviceResponse:
    """Generate one clear, timed Bengali next step using the farmer's briefing and weather."""
    if weather.get("unsafe_weather"):
        return AdviceResponse(
            advice_bn="এখন আপনার এলাকায় ঘূর্ণিঝড়/দুর্যোগের সতর্কতা রয়েছে। দয়া করে এখন মাঠে যাবেন না এবং নিরাপদ স্থানে থাকুন।",
            advice_en="An official severe weather warning is active in your area. Do not visit the field right now; stay safe.",
            timed_action_bn="আবহাওয়া স্বাভাবিক হলে তবেই জমির অবস্থা দেখুন।",
            refer_extension_worker=False,
            follow_up_days=2,
            briefing_used=briefing,
            weather_warning=weather,
            report_id=report_id,
        )

    text = message_bn.strip()
    leaf_spot_keywords = ("দাগ", "বাদামি", "পাতা", "spot", "leaf", "blight")
    water_keywords = ("জল", "পানি", "জমে", "বন্যা", "flood", "water")

    if any(k in text.lower() for k in leaf_spot_keywords):
        return AdviceResponse(
            advice_bn="পাতায় দাগের একাধিক কারণ থাকতে পারে, তাই অনুমান করে কোনো কীটনাশক দেবেন না। আজ বিকেলে আক্রান্ত পাতার ছবি তুলে কৃষি সহায়ককে দেখান।",
            advice_en="Leaf spots can have several causes, so avoid guessing a pesticide. This afternoon, photograph the affected leaves and show them to an agricultural extension worker.",
            timed_action_bn="আজ বিকেলে আক্রান্ত পাতার ছবি তুলে কৃষি সহায়ককে দেখান।",
            refer_extension_worker=True,
            follow_up_days=10,
            briefing_used=briefing,
            weather_warning=weather,
            report_id=report_id,
        )

    if any(k in text.lower() for k in water_keywords):
        return AdviceResponse(
            advice_bn="জমিতে জমে থাকা জল ধীরে ধীরে বের করার ব্যবস্থা করুন। আবহাওয়া নিরাপদ থাকলে কাল সকালে আলের মুখ পরীক্ষা করুন।",
            advice_en="Arrange to drain standing water gradually. If weather is safe, check the bund outlets tomorrow morning.",
            timed_action_bn="কাল সকালে জমির আলের জল নিকাশি নালা পরীক্ষা করুন।",
            refer_extension_worker=False,
            follow_up_days=3,
            briefing_used=briefing,
            weather_warning=weather,
            report_id=report_id,
        )

    return AdviceResponse(
        advice_bn="সমস্যাটি নিশ্চিত করতে অনুমান করে ওষুধ দেবেন না। আগামীকাল সকালে জমির আক্রান্ত অংশের ছবি তুলে স্থানীয় কৃষি সহায়কের সাথে কথা বলুন।",
        advice_en="Avoid guessing treatments. Tomorrow morning, take a photo of the affected crop and consult your local agricultural extension worker.",
        timed_action_bn="আগামীকাল সকালে ছবি তুলে কৃষি সহায়কের সাথে কথা বলুন।",
        refer_extension_worker=True,
        follow_up_days=7,
        briefing_used=briefing,
        weather_warning=weather,
        report_id=report_id,
    )


def generate_follow_up_advice(
    outcome: FollowUpOutcome,
    briefing: dict[str, Any],
    weather: dict[str, Any],
    report_id: str,
) -> AdviceResponse:
    """Generate the next timed action after the farmer confirms a follow-up outcome."""
    if outcome == FollowUpOutcome.DECREASED:
        return AdviceResponse(
            advice_bn="ভালো খবর! আপনার জমির অবস্থা উন্নতির দিকে। আগামী ৭ দিন জমিতে জল ও নতুন পাতা নজরদারিতে রাখুন।",
            advice_en="Good news! The symptoms have decreased. Keep monitoring water levels and new leaves over the next 7 days.",
            timed_action_bn="৭ দিন পর আবার জমির নতুন পাতা পরীক্ষা করুন।",
            refer_extension_worker=False,
            follow_up_days=7,
            briefing_used=briefing,
            weather_warning=weather,
            report_id=report_id,
        )

    if outcome == FollowUpOutcome.INCREASED:
        return AdviceResponse(
            advice_bn="দাগ বা সমস্যা বেড়েছে বলে অনুমান করে কোনো ওষুধ দেবেন না। আজই আক্রান্ত পাতার ছবি ও নমুনা নিয়ে স্থানীয় কৃষি সহায়কের কাছে যান।",
            advice_en="Since symptoms have increased, do not guess a treatment. Visit your local agricultural extension worker today with photos and a sample.",
            timed_action_bn="আজই কৃষি সহায়কের সাথে দেখা করে পরামর্শ নিন।",
            refer_extension_worker=True,
            follow_up_days=3,
            briefing_used=briefing,
            weather_warning=weather,
            report_id=report_id,
        )

    return AdviceResponse(
        advice_bn="অবস্থা একই থাকলে আগামী ৩ দিন পর্যবেক্ষণ করুন এবং প্রয়োজনে কৃষি সহায়কের পরামর্শ নিন।",
        advice_en="If unchanged, observe for the next 3 days and consult an agricultural extension worker if needed.",
        timed_action_bn="৩ দিন পর আবার অবস্থা দেখে জানান।",
        refer_extension_worker=True,
        follow_up_days=3,
        briefing_used=briefing,
        weather_warning=weather,
        report_id=report_id,
    )
