from __future__ import annotations

import json
import os
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional

import httpx


class GeniffyClient:
    """Server-side Geniffy memory adapter with per-farmer isolated spaces.

    When GENIFFY_API_KEY is set, requests are forwarded to the configured
    Geniffy service. Otherwise, a local JSON-backed store per farmer is used
    so the application and 3-minute demo work out of the box.
    """

    def __init__(
        self,
        api_key: Optional[str] = None,
        base_url: Optional[str] = None,
        data_dir: Optional[str] = None,
    ) -> None:
        self.api_key = api_key if api_key is not None else os.getenv("GENIFFY_API_KEY", "").strip()
        self.base_url = (base_url or os.getenv("GENIFFY_BASE_URL", "https://api.geniffy.example/v1")).rstrip("/")
        self.data_dir = Path(data_dir or os.getenv("KHETSATHI_DATA_DIR", "./data"))
        self.data_dir.mkdir(parents=True, exist_ok=True)

    def _space_path(self, farmer_id: str) -> Path:
        safe_id = "".join(c for c in farmer_id if c.isalnum() or c in ("-", "_")) or "default"
        return self.data_dir / f"space_{safe_id}.json"

    def _load_space(self, farmer_id: str) -> dict[str, Any]:
        path = self._space_path(farmer_id)
        if not path.exists():
            return {"farmer_id": farmer_id, "profile": None, "memories": []}
        with path.open("r", encoding="utf-8") as f:
            return json.load(f)

    def _save_space(self, farmer_id: str, data: dict[str, Any]) -> None:
        path = self._space_path(farmer_id)
        with path.open("w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2, default=str)

    def save_profile(self, farmer_id: str, profile: dict[str, Any]) -> dict[str, Any]:
        space = self._load_space(farmer_id)
        space["profile"] = profile
        self._save_space(farmer_id, space)
        return profile

    def get_profile(self, farmer_id: str) -> Optional[dict[str, Any]]:
        return self._load_space(farmer_id).get("profile")

    def save_memory(self, farmer_id: str, kind: str, payload: dict[str, Any]) -> dict[str, Any]:
        """Save a confirmed farmer update into the farmer's Geniffy space."""
        entry = {
            "memory_id": str(uuid.uuid4()),
            "kind": kind,
            "created_at": datetime.now(timezone.utc).isoformat(),
            "payload": payload,
        }
        if self.api_key:
            try:
                httpx.post(
                    f"{self.base_url}/spaces/{farmer_id}/memories",
                    headers={"Authorization": f"Bearer {self.api_key}"},
                    json=entry,
                    timeout=5.0,
                )
            except httpx.HTTPError:
                pass  # Fall back to local space so farmer data is never lost

        space = self._load_space(farmer_id)
        space["memories"].append(entry)
        self._save_space(farmer_id, space)
        return entry

    def get_briefing(self, farmer_id: str, field_id: Optional[str] = None) -> dict[str, Any]:
        """Retrieve a structured briefing from the farmer's Geniffy space before generating advice."""
        space = self._load_space(farmer_id)
        memories = space.get("memories", [])
        if field_id:
            relevant = [
                m for m in memories
                if m.get("payload", {}).get("field_id") == field_id
            ]
        else:
            relevant = memories

        fields = [m["payload"] for m in memories if m.get("kind") == "field"]
        reports = [m for m in relevant if m.get("kind") == "problem_report"]
        follow_ups = [m for m in relevant if m.get("kind") == "follow_up"]
        cyclone_notes = [m for m in relevant if m.get("kind") == "cyclone_report"]

        pending_follow_up = None
        if reports:
            latest_report = reports[-1]
            report_id = latest_report["payload"].get("report_id")
            resolved = any(
                f["payload"].get("report_id") == report_id for f in follow_ups
            )
            if not resolved:
                pending_follow_up = latest_report

        return {
            "farmer_id": farmer_id,
            "profile": space.get("profile"),
            "total_memories": len(memories),
            "fields": fields,
            "recent_reports": reports[-5:],
            "recent_follow_ups": follow_ups[-5:],
            "cyclone_notes": cyclone_notes[-3:],
            "pending_follow_up": pending_follow_up,
        }

    def list_memories(self, farmer_id: str) -> dict[str, Any]:
        space = self._load_space(farmer_id)
        return {
            "farmer_id": farmer_id,
            "profile": space.get("profile"),
            "memories": space.get("memories", []),
        }

    def delete_memory(self, farmer_id: str, memory_id: Optional[str] = None) -> dict[str, Any]:
        """Delete a single memory or wipe the farmer's entire Geniffy space."""
        if memory_id is None:
            path = self._space_path(farmer_id)
            if path.exists():
                path.unlink()
            return {"deleted": "all", "farmer_id": farmer_id}

        space = self._load_space(farmer_id)
        before = len(space.get("memories", []))
        space["memories"] = [m for m in space.get("memories", []) if m.get("memory_id") != memory_id]
        self._save_space(farmer_id, space)
        return {
            "deleted": memory_id,
            "removed_count": before - len(space["memories"]),
            "farmer_id": farmer_id,
        }
