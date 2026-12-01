from fastapi import FastAPI, HTTPException, Request, BackgroundTasks
from pydantic import BaseModel, Field, validator
from typing import List, Optional
from datetime import datetime
import uuid
import asyncio

app = FastAPI(title="IncidentStreamAPI", version="0.1.0")


@app.get("/health")
async def health_check():
    """Simple health endpoint."""
    return {"status": "ok", "timestamp": datetime.utcnow().isoformat() + "Z"}


class Incident(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()), description="Unique incident identifier")
    type: str = Field(..., description="Type of incident (e.g., accident, flood)")
    description: Optional[str] = Field(None, description="Short description of the incident")
    severity: int = Field(..., ge=1, le=5, description="Severity level from 1 (low) to 5 (critical)")
    latitude: float = Field(..., ge=-90, le=90, description="Latitude of the incident")
    longitude: float = Field(..., ge=-180, le=180, description="Longitude of the incident")
    reported_at: datetime = Field(default_factory=datetime.utcnow, description="Timestamp of report")

    @validator("type")
    def type_must_not_be_empty(cls, v):
        if not v.strip():
            raise ValueError("type must not be empty")
        return v


# In‑memory store for demo purposes
_incident_store: List[Incident] = []


@app.post("/incidents", response_model=Incident, status_code=201)
async def create_incident(incident: Incident, background_tasks: BackgroundTasks):
    """
    Receive a new incident report.
    In a real system this would be persisted and forwarded to subscribed webhooks.
    """
    _incident_store.append(incident)
    background_tasks.add_task(_notify_webhooks, incident)
    return incident


@app.get("/incidents", response_model=List[Incident])
async def list_incidents(
    severity: Optional[int] = None,
    incident_type: Optional[str] = None,
    limit: int = 100,
):
    """
    Retrieve recent incidents, optionally filtered by severity or type.
    """
    results = _incident_store
    if severity is not None:
        results = [i for i in results if i.severity == severity]
    if incident_type:
        results = [i for i in results if i.type.lower() == incident_type.lower()]
    return results[:limit]


# Simple webhook registry for demo (in‑memory)
_webhook_urls: List[str] = []


class WebhookRegister(BaseModel):
    url: str = Field(..., description="Target URL to receive incident notifications")


@app.post("/webhooks/register", status_code=201)
async def register_webhook(reg: WebhookRegister):
    """Register a URL to receive incident notifications."""
    if reg.url in _webhook_urls:
        raise HTTPException(status_code=400, detail="Webhook already registered")
    _webhook_urls.append(reg.url)
    return {"message": "Webhook registered", "url": reg.url}


async def _notify_webhooks(incident: Incident):
    """Background task that POSTs incident data to each registered webhook."""
    import httpx

    async with httpx.AsyncClient(timeout=5) as client:
        payload = incident.dict()
        for url in list(_webhook_urls):
            try:
                await client.post(url, json=payload)
            except Exception:
                # In a real system we would handle retries, back‑off, and removal of dead hooks
                pass


# Demo endpoint showing a GeoJSON FeatureCollection of recent incidents
@app.get("/incidents/geojson")
async def incidents_geojson():
    """
    Return incidents as a GeoJSON FeatureCollection.
    Useful for interactive maps.
    """
    features = [
        {
            "type": "Feature",
            "properties": {
                "id": inc.id,
                "type": inc.type,
                "severity": inc.severity,
                "description": inc.description,
                "reported_at": inc.reported_at.isoformat() + "Z",
            },
            "geometry": {
                "type": "Point",
                "coordinates": [inc.longitude, inc.latitude],
            },
        }
        for inc in _incident_store
    ]
    return {"type": "FeatureCollection", "features": features}
