"""FastAPI application for AI-assisted lead intake and qualification."""

from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Query, status

from app.database import create_lead, get_lead, initialize_database, list_leads
from app.notifications import notify_n8n
from app.qualifier import qualify_lead
from app.schemas import LeadCreate, LeadResponse


@asynccontextmanager
async def lifespan(_: FastAPI):
    initialize_database()
    yield


app = FastAPI(
    title="AI Lead Generation Agent",
    description="Capture, qualify, and store sales leads with optional AI and n8n automation.",
    version="0.1.0",
    lifespan=lifespan,
)


@app.get("/", tags=["system"])
def root():
    return {
        "name": "AI Lead Generation Agent",
        "status": "running",
        "docs": "/docs",
    }


@app.get("/health", tags=["system"])
def health():
    return {"status": "healthy"}


@app.post("/leads", response_model=LeadResponse, status_code=status.HTTP_201_CREATED, tags=["leads"])
def create_lead_endpoint(payload: LeadCreate):
    qualification = qualify_lead(payload.message)
    lead = create_lead(
        {
            "name": payload.name.strip(),
            "email": str(payload.email).lower(),
            "message": payload.message.strip(),
            **qualification,
        }
    )
    notification_sent = notify_n8n(lead)
    return {**lead, "notification_sent": notification_sent}


@app.get("/leads", response_model=list[LeadResponse], tags=["leads"])
def list_leads_endpoint(
    limit: int = Query(default=100, ge=1, le=500),
    offset: int = Query(default=0, ge=0),
):
    return list_leads(limit=limit, offset=offset)


@app.get("/leads/{lead_id}", response_model=LeadResponse, tags=["leads"])
def get_lead_endpoint(lead_id: int):
    lead = get_lead(lead_id)
    if lead is None:
        raise HTTPException(status_code=404, detail="Lead not found.")
    return lead
