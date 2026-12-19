from __future__ import annotations

import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.advisor import generate_follow_up_advice, generate_problem_advice
from app.geniffy_client import GeniffyClient
from app.models import (
    AdviceResponse,
    ConsentRequest,
    CycloneReport,
    FieldCreate,
    FollowUpSubmit,
    ProblemReport,
)
from app.weather import get_weather_and_warnings, set_demo_cyclone_warning

load_dotenv()

app = FastAPI(
    title="KhetSathi (ক্ষেতসাথী)",
    description="A Bengali-speaking personal farm assistant",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

geniffy = GeniffyClient()

STATIC_DIR = Path(__file__).resolve().parent.parent / "static"
if STATIC_DIR.exists():
    app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")


@app.get("/")
def serve_index() -> FileResponse:
    index_path = STATIC_DIR / "index.html"
    if not index_path.exists():
        raise HTTPException(status_code=404, detail="Web UI not found")
    return FileResponse(str(index_path))


@app.get("/api/health")
def health() -> dict:
    return {"status": "ok", "app": "KhetSathi"}


@app.post("/api/consent")
def save_consent(req: ConsentRequest) -> dict:
    if not req.consent_given:
        raise HTTPException(
            status_code=400,
            detail="Farmer consent is required before creating a Geniffy memory space.",
        )
    profile = geniffy.save_profile(req.farmer_id, req.model_dump())
    return {"status": "saved", "profile": profile}


@app.post("/api/fields")
def create_field(req: FieldCreate) -> dict:
    profile = geniffy.get_profile(req.farmer_id)
    if not profile or not profile.get("consent_given"):
        raise HTTPException(status_code=403, detail="Consent required before saving field records.")

    field_id = f"field-{uuid.uuid4().hex[:8]}"
    record = {
        **req.model_dump(mode="json"),
        "field_id": field_id,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
    entry = geniffy.save_memory(req.farmer_id, "field", record)
    return {"status": "saved", "field": record, "memory_id": entry["memory_id"]}


@app.get("/api/fields/{farmer_id}")
def list_fields(farmer_id: str) -> dict:
    briefing = geniffy.get_briefing(farmer_id)
    return {"farmer_id": farmer_id, "fields": briefing["fields"]}


@app.get("/api/briefing/{farmer_id}")
def get_briefing(farmer_id: str, field_id: Optional[str] = None) -> dict:
    briefing = geniffy.get_briefing(farmer_id, field_id=field_id)
    pending = briefing.get("pending_follow_up")
    follow_up_question_bn = None
    if pending:
        follow_up_question_bn = (
            "আগে আপনি জমির সমস্যার কথা বলেছিলেন। এখন কি তা কমেছে, নাকি বেড়েছে?"
        )
    return {
        "briefing": briefing,
        "follow_up_question_bn": follow_up_question_bn,
    }


@app.post("/api/report", response_model=AdviceResponse)
def report_problem(req: ProblemReport) -> AdviceResponse:
    briefing = geniffy.get_briefing(req.farmer_id, field_id=req.field_id)
    profile = briefing.get("profile") or {}
    district = profile.get("district", "South 24 Parganas")
    flood_fields = [f["field_name"] for f in briefing.get("fields", []) if f.get("flood_prone")]

    weather = get_weather_and_warnings(district=district, flood_prone_fields=flood_fields)

    report_id = f"rep-{uuid.uuid4().hex[:8]}"
    report_payload = {
        "report_id": report_id,
        "field_id": req.field_id,
        "message_bn": req.message_bn,
        "confirmed_action": req.confirmed_action,
    }
    geniffy.save_memory(req.farmer_id, "problem_report", report_payload)

    return generate_problem_advice(
        message_bn=req.message_bn,
        briefing=briefing,
        weather=weather,
        report_id=report_id,
    )


@app.post("/api/follow-up", response_model=AdviceResponse)
def submit_follow_up(req: FollowUpSubmit) -> AdviceResponse:
    briefing = geniffy.get_briefing(req.farmer_id, field_id=req.field_id)
    profile = briefing.get("profile") or {}
    district = profile.get("district", "South 24 Parganas")
    flood_fields = [f["field_name"] for f in briefing.get("fields", []) if f.get("flood_prone")]

    weather = get_weather_and_warnings(district=district, flood_prone_fields=flood_fields)

    geniffy.save_memory(
        req.farmer_id,
        "follow_up",
        {
            "report_id": req.report_id,
            "field_id": req.field_id,
            "outcome": req.outcome.value,
            "notes_bn": req.notes_bn,
        },
    )

    return generate_follow_up_advice(
        outcome=req.outcome,
        briefing=briefing,
        weather=weather,
        report_id=req.report_id,
    )


@app.get("/api/weather/{farmer_id}")
def check_weather(farmer_id: str) -> dict:
    briefing = geniffy.get_briefing(farmer_id)
    profile = briefing.get("profile") or {}
    district = profile.get("district", "South 24 Parganas")
    flood_fields = [f["field_name"] for f in briefing.get("fields", []) if f.get("flood_prone")]
    return get_weather_and_warnings(district=district, flood_prone_fields=flood_fields)


@app.post("/api/cyclone-report")
def report_cyclone_recovery(req: CycloneReport) -> dict:
    entry = geniffy.save_memory(req.farmer_id, "cyclone_report", req.model_dump())
    return {
        "status": "saved",
        "memory_id": entry["memory_id"],
        "message_bn": "ঝড়-পরবর্তী জমির তথ্য সংরক্ষণ করা হয়েছে।",
    }


@app.post("/api/demo/cyclone")
def toggle_demo_cyclone(active: bool = True) -> dict:
    return set_demo_cyclone_warning(active)


@app.post("/api/demo/seed-ratan")
def seed_ratan_demo() -> dict:
    """Seed Ratan's fictional profile and paddy field for the 3-minute demo."""
    farmer_id = "ratan"
    geniffy.delete_memory(farmer_id)
    geniffy.save_profile(
        farmer_id,
        {
            "farmer_id": farmer_id,
            "farmer_name": "রতন (Ratan)",
            "district": "South 24 Parganas",
            "consent_given": True,
        },
    )
    field_id = "field-ratan-paddy"
    geniffy.save_memory(
        farmer_id,
        "field",
        {
            "farmer_id": farmer_id,
            "field_id": field_id,
            "field_name": "উত্তর পাড়ার ধান জমি",
            "crop": "ধান (Paddy)",
            "sowing_date": "2026-07-10",
            "soil_type": "দোআঁশ মাটি (Loamy)",
            "earlier_damage": "গত বছর ঘূর্ণিঝড়ে আংশিক জল জমেছিল",
            "flood_prone": True,
            "state_name": "West Bengal",
            "location_label": "South 24 Parganas, West Bengal",
            "latitude": 22.1352,
            "longitude": 88.4016,
            "created_at": datetime.now(timezone.utc).isoformat(),
        },
    )
    return {"status": "seeded", "farmer_id": farmer_id, "field_id": field_id}


@app.get("/api/memory/{farmer_id}")
def view_memory(farmer_id: str) -> dict:
    return geniffy.list_memories(farmer_id)


@app.delete("/api/memory/{farmer_id}")
def delete_memory(farmer_id: str, memory_id: Optional[str] = None) -> dict:
    return geniffy.delete_memory(farmer_id, memory_id=memory_id)
