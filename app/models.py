from __future__ import annotations

from datetime import date, datetime
from enum import Enum
from typing import Optional
from pydantic import BaseModel, Field


class ConsentRequest(BaseModel):
    farmer_id: str = Field(..., min_length=1, description="Unique farmer identifier")
    farmer_name: str = Field(..., min_length=1, description="Farmer display name")
    district: str = Field(default="South 24 Parganas", description="District or block")
    consent_given: bool = Field(..., description="Explicit consent to store farm memory")


class FieldCreate(BaseModel):
    farmer_id: str
    field_name: str = Field(..., min_length=1)
    crop: str = Field(..., min_length=1)
    sowing_date: date
    soil_type: str = Field(..., min_length=1)
    earlier_damage: Optional[str] = None
    flood_prone: bool = False
    state_name: Optional[str] = None
    location_label: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None


class FieldRecord(FieldCreate):
    field_id: str
    created_at: datetime


class ProblemReport(BaseModel):
    farmer_id: str
    field_id: str
    message_bn: str = Field(..., min_length=1, description="Farmer's Bengali voice/text report")
    confirmed_action: Optional[str] = None


class FollowUpOutcome(str, Enum):
    DECREASED = "decreased"
    INCREASED = "increased"
    SAME = "same"


class FollowUpSubmit(BaseModel):
    farmer_id: str
    field_id: str
    report_id: str
    outcome: FollowUpOutcome
    notes_bn: Optional[str] = None


class CycloneReport(BaseModel):
    farmer_id: str
    field_id: str
    standing_water: bool = False
    crop_damage: str = Field(default="none", description="none | partial | severe")
    notes_bn: Optional[str] = None


class AdviceResponse(BaseModel):
    advice_bn: str
    advice_en: str
    timed_action_bn: str
    refer_extension_worker: bool = False
    follow_up_days: Optional[int] = None
    briefing_used: dict
    weather_warning: Optional[dict] = None
    report_id: Optional[str] = None
