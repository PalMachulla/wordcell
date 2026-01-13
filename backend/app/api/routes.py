"""
API routes for AI readiness and Digital Presence assessments
"""

import uuid
import asyncio
import json
from datetime import datetime
from typing import Dict, Any, List, Optional
from enum import Enum
from fastapi import APIRouter, HTTPException, BackgroundTasks
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field

from app.services.assessment_service import AssessmentService, AssessmentStatus
from app.services.digital_presence_service import DigitalPresenceService, AssessmentStatus as DPAssessmentStatus
from app.config.settings import settings


# In-memory event store for SSE streaming
# Maps assessment_id -> list of events
_progress_events: Dict[str, List[Dict[str, Any]]] = {}
_event_cursors: Dict[str, int] = {}  # Track last read position per client


def add_progress_event(assessment_id: str, event_type: str, message: str, detail: str = None):
    """Add a progress event for an assessment"""
    if assessment_id not in _progress_events:
        _progress_events[assessment_id] = []

    event = {
        "timestamp": datetime.utcnow().isoformat(),
        "type": event_type,
        "message": message,
        "detail": detail
    }
    _progress_events[assessment_id].append(event)


def get_progress_events(assessment_id: str, cursor: int = 0) -> List[Dict[str, Any]]:
    """Get progress events for an assessment starting from cursor"""
    if assessment_id not in _progress_events:
        return []
    return _progress_events[assessment_id][cursor:]


def clear_progress_events(assessment_id: str):
    """Clear progress events for an assessment"""
    if assessment_id in _progress_events:
        del _progress_events[assessment_id]


class AssessmentType(str, Enum):
    """Type of assessment to conduct"""
    AI_READINESS = "ai_readiness"
    DIGITAL_PRESENCE = "digital_presence"


# Request/Response models
class StartAssessmentRequest(BaseModel):
    company_name: str = Field(..., description="Name of the company to assess")
    company_website: Optional[str] = Field(None, description="Company website URL")
    industry: Optional[str] = Field(None, description="Industry classification")
    assessment_type: AssessmentType = Field(
        default=AssessmentType.AI_READINESS,
        description="Type of assessment: ai_readiness or digital_presence"
    )


class AssessmentStatusResponse(BaseModel):
    assessment_id: str
    status: str = Field(..., description="Assessment status")
    progress: int = Field(0, ge=0, le=100, description="Progress percentage")
    message: str = Field("", description="Status message")


class ChatMessage(BaseModel):
    role: str = Field(..., description="Message role (user/assistant)")
    content: str = Field(..., description="Message content")


class ChatRequest(BaseModel):
    assessment_id: str
    message: str


class ChatResponse(BaseModel):
    assessment_id: str
    response: str
    suggestions: List[str] = Field(default_factory=list)


# Initialize router
router = APIRouter(prefix="/api", tags=["assessment"])

# Global assessment services (in production, use dependency injection)
assessment_service: Optional[AssessmentService] = None
digital_presence_service: Optional[DigitalPresenceService] = None


def get_assessment_service() -> AssessmentService:
    """Get or create AI readiness assessment service instance"""
    global assessment_service
    if assessment_service is None:
        assessment_service = AssessmentService(
            anthropic_api_key=settings.anthropic_api_key,
            tavily_api_key=settings.tavily_api_key
        )
    return assessment_service


def get_digital_presence_service() -> DigitalPresenceService:
    """Get or create Digital Presence assessment service instance"""
    global digital_presence_service
    if digital_presence_service is None:
        digital_presence_service = DigitalPresenceService(
            anthropic_api_key=settings.anthropic_api_key
        )
    return digital_presence_service


async def run_assessment_background(assessment_id: str, service: AssessmentService):
    """Background task to run the complete AI readiness assessment"""
    try:
        # Step 1: Conduct research
        research_result = await service.conduct_research(assessment_id)

        # Step 2: Complete assessment with analysis
        await service.complete_assessment(
            assessment_id=assessment_id,
            research_findings=research_result["research_findings"]
        )

    except Exception as e:
        print(f"Error in background assessment {assessment_id}: {str(e)}")
        assessment = service.get_assessment(assessment_id)
        if assessment:
            assessment["status"] = AssessmentStatus.ERROR
            assessment["error"] = str(e)


async def run_digital_presence_background(assessment_id: str, service: DigitalPresenceService):
    """Background task to run the complete Digital Presence assessment"""
    try:
        add_progress_event(assessment_id, "info", "Starting Digital Presence analysis")
        add_progress_event(assessment_id, "info", "Initializing LangGraph ReAct agent")

        # Step 1: Analyze website HTML
        add_progress_event(assessment_id, "phase", "HTML Analysis", "Starting website analysis")
        analysis_result = await service.analyze_website(assessment_id, progress_callback=add_progress_event)

        # Step 2: Complete assessment with dimension scoring
        add_progress_event(assessment_id, "phase", "Dimension Scoring", "Analyzing 8 dimensions")
        await service.complete_assessment(
            assessment_id=assessment_id,
            analysis_findings=analysis_result.get("analysis_summary", ""),
            progress_callback=add_progress_event
        )

        add_progress_event(assessment_id, "complete", "Assessment complete", "All dimensions scored")

    except Exception as e:
        print(f"Error in digital presence assessment {assessment_id}: {str(e)}")
        add_progress_event(assessment_id, "error", "Assessment failed", str(e))
        assessment = service.get_assessment(assessment_id)
        if assessment:
            assessment["status"] = DPAssessmentStatus.ERROR
            assessment["error"] = str(e)


@router.post("/assessments", response_model=Dict[str, str])
async def start_assessment(
    request: StartAssessmentRequest,
    background_tasks: BackgroundTasks
):
    """
    Start a new assessment (AI Readiness or Digital Presence)

    This endpoint initiates the assessment process and returns an assessment ID.
    The assessment runs in the background and can be polled for status.
    """
    # Generate unique assessment ID
    assessment_id = str(uuid.uuid4())

    if request.assessment_type == AssessmentType.DIGITAL_PRESENCE:
        # Digital Presence assessment requires a website
        if not request.company_website:
            raise HTTPException(
                status_code=400,
                detail="company_website is required for Digital Presence assessments"
            )

        service = get_digital_presence_service()

        # Initialize assessment
        await service.start_assessment(
            assessment_id=assessment_id,
            company_name=request.company_name,
            company_website=request.company_website,
            industry=request.industry
        )

        # Run assessment in background
        background_tasks.add_task(run_digital_presence_background, assessment_id, service)

        return {
            "assessment_id": assessment_id,
            "status": "started",
            "assessment_type": "digital_presence",
            "message": f"Digital Presence assessment started for {request.company_name}"
        }

    else:
        # Default: AI Readiness assessment
        service = get_assessment_service()

        # Initialize assessment
        await service.start_assessment(
            assessment_id=assessment_id,
            company_name=request.company_name,
            company_website=request.company_website,
            industry=request.industry
        )

        # Run assessment in background
        background_tasks.add_task(run_assessment_background, assessment_id, service)

        return {
            "assessment_id": assessment_id,
            "status": "started",
            "assessment_type": "ai_readiness",
            "message": f"AI Readiness assessment started for {request.company_name}"
        }


@router.get("/assessments/{assessment_id}/status", response_model=AssessmentStatusResponse)
async def get_assessment_status(assessment_id: str):
    """
    Get the current status of an assessment

    Poll this endpoint to check the progress of a running assessment.
    """
    # Try both services to find the assessment
    ai_service = get_assessment_service()
    dp_service = get_digital_presence_service()

    assessment = ai_service.get_assessment(assessment_id)
    if not assessment:
        assessment = dp_service.get_assessment(assessment_id)

    if not assessment:
        raise HTTPException(status_code=404, detail="Assessment not found")

    assessment_type = assessment.get("assessment_type", "ai_readiness")

    # Calculate progress based on status
    progress_map = {
        "pending": 0,
        "researching": 30,
        "analyzing": 70,
        "completed": 100,
        "error": 0
    }

    # Type-aware status messages
    if assessment_type == "digital_presence":
        status_messages = {
            "pending": "Assessment queued...",
            "researching": "Analyzing website HTML and structure...",
            "analyzing": "Scoring SEO/AEO/CRO dimensions...",
            "completed": "Assessment complete!",
            "error": f"Error: {assessment.get('error', 'Unknown error')}"
        }
    else:
        status_messages = {
            "pending": "Assessment queued...",
            "researching": "Researching company AI capabilities...",
            "analyzing": "Analyzing maturity across dimensions...",
            "completed": "Assessment complete!",
            "error": f"Error: {assessment.get('error', 'Unknown error')}"
        }

    status_value = assessment["status"]
    if hasattr(status_value, 'value'):
        status_value = status_value.value

    return AssessmentStatusResponse(
        assessment_id=assessment_id,
        status=status_value,
        progress=progress_map.get(status_value, 0),
        message=status_messages.get(status_value, "Processing...")
    )


@router.get("/assessments/{assessment_id}", response_model=Dict[str, Any])
async def get_assessment_results(assessment_id: str):
    """
    Get the complete results of an assessment

    Returns the full assessment report including scores, recommendations, and insights.
    Only available once the assessment is completed.
    """
    # Try both services to find the assessment
    ai_service = get_assessment_service()
    dp_service = get_digital_presence_service()

    assessment = ai_service.get_assessment(assessment_id)
    if not assessment:
        assessment = dp_service.get_assessment(assessment_id)

    if not assessment:
        raise HTTPException(status_code=404, detail="Assessment not found")

    status_value = assessment["status"]
    if hasattr(status_value, 'value'):
        status_value = status_value.value

    if status_value != "completed":
        raise HTTPException(
            status_code=400,
            detail=f"Assessment not yet completed. Current status: {status_value}"
        )

    return dict(assessment)


@router.get("/assessments", response_model=List[Dict[str, Any]])
async def list_assessments():
    """
    List all assessments

    Returns a list of all assessments with their basic information.
    """
    ai_service = get_assessment_service()
    dp_service = get_digital_presence_service()

    # Get assessments from both services
    ai_assessments = ai_service.list_assessments()
    dp_assessments = dp_service.list_assessments()

    # Deduplicate by assessment_id (both services may return same records)
    seen_ids = set()
    unique_assessments = []
    for a in ai_assessments + dp_assessments:
        if a["assessment_id"] not in seen_ids:
            seen_ids.add(a["assessment_id"])
            unique_assessments.append(a)

    # Sort by timestamp (most recent first)
    unique_assessments.sort(key=lambda x: x.get("timestamp", ""), reverse=True)

    # Return simplified list
    return [
        {
            "assessment_id": a["assessment_id"],
            "company_name": a["company_name"],
            "assessment_type": a.get("assessment_type", "ai_readiness"),
            "status": a["status"],
            "overall_score": a.get("overall_score"),
            "overall_maturity_level": a.get("overall_maturity_level"),
            "timestamp": a["timestamp"]
        }
        for a in unique_assessments
    ]


@router.post("/chat", response_model=ChatResponse)
async def chat_about_assessment(request: ChatRequest):
    """
    Chat about an assessment to get more insights or ask questions

    This endpoint allows users to ask follow-up questions about an assessment.
    """
    service = get_assessment_service()
    assessment = service.get_assessment(request.assessment_id)

    if not assessment:
        raise HTTPException(status_code=404, detail="Assessment not found")

    # Simple response for now (can be enhanced with a chat agent)
    response = f"This is a placeholder response for: {request.message}"

    suggestions = [
        "What are the top priorities for improvement?",
        "How does this compare to industry benchmarks?",
        "What quick wins can we implement?"
    ]

    return ChatResponse(
        assessment_id=request.assessment_id,
        response=response,
        suggestions=suggestions
    )


@router.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "service": "AI Readiness Assessment API"}


@router.get("/assessments/{assessment_id}/stream")
async def stream_assessment_progress(assessment_id: str):
    """
    Stream real-time progress events via Server-Sent Events (SSE)

    Connect to this endpoint to receive live updates as the assessment runs.
    """
    async def event_generator():
        cursor = 0
        heartbeat_count = 0

        # Send initial connection event
        yield f"data: {json.dumps({'type': 'info', 'message': 'Connected to progress stream', 'detail': assessment_id})}\n\n"

        while True:
            # Get new events since last cursor
            events = get_progress_events(assessment_id, cursor)

            for event in events:
                yield f"data: {json.dumps(event)}\n\n"
                cursor += 1

            # Check if assessment is complete or errored
            ai_service = get_assessment_service()
            dp_service = get_digital_presence_service()

            assessment = ai_service.get_assessment(assessment_id)
            if not assessment:
                assessment = dp_service.get_assessment(assessment_id)

            if assessment:
                status = assessment.get("status", "")
                if hasattr(status, 'value'):
                    status = status.value

                if status in ["completed", "error"]:
                    # Send final status event
                    yield f"data: {json.dumps({'type': 'done', 'status': status})}\n\n"
                    break

            # Send heartbeat every 5 iterations to keep connection alive
            heartbeat_count += 1
            if heartbeat_count >= 5:
                yield f": heartbeat\n\n"
                heartbeat_count = 0

            await asyncio.sleep(0.5)

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
            "Access-Control-Allow-Origin": "*",
            "Access-Control-Allow-Headers": "*",
        }
    )
