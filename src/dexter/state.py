"""
State Schema for Hospital Receptionist

This defines the shared state flowing through the LangGraph.
Each agent reads from and writes to this state.
"""

from typing import Annotated, Literal, Optional
from typing_extensions import TypedDict
from datetime import datetime
import uuid

from langgraph.graph.message import add_messages
from pydantic import BaseModel, Field, field_validator


# ============== Pydantic Models (Validation) ==============

class PatientInfo(BaseModel):
    """Patient metadata - validated"""
    patient_id: Optional[str] = None
    name: Optional[str] = None
    age: Optional[int] = Field(default=None, ge=0, le=120)
    contact: Optional[str] = None


class MedicalContext(BaseModel):
    """Medical context extracted from user query"""
    symptoms: list[str] = Field(default_factory=list)
    department: Optional[Literal["ortho", "cardio", "endo"]] = None
    issue_description: Optional[str] = None
    urgency: Literal["low", "medium", "high", "emergency"] = "medium"

    @field_validator("urgency", mode="before")
    @classmethod
    def normalize_urgency(cls, v: str) -> str:
        if isinstance(v, str):
            return v.lower().strip()
        return v


class DoctorInfo(BaseModel):
    """Doctor assignment from department agents"""
    doctor_id: Optional[str] = None
    doctor_name: Optional[str] = None
    department: Optional[str] = None
    available_slots: list[str] = Field(default_factory=list)


class AppointmentRequest(BaseModel):
    """Appointment booking details"""
    appointment_id: Optional[str] = None
    requested_date: Optional[str] = None
    requested_time: Optional[str] = None
    status: Literal["pending", "confirmed", "cancelled"] = "pending"


# ============== Main Graph State ==============

class DexterState(TypedDict):
    """
    Main state flowing through LangGraph.
    
    Why TypedDict?
    - LangGraph's native format
    - Supports Annotated reducers (add_messages)
    """
    
    # === Conversation ===
    messages: Annotated[list, add_messages]
    user_query: str
    
    # === Intent Classification ===
    intent: Optional[Literal["ortho", "cardio", "endo", "general", "unknown"]]
    intent_confidence: float
    
    # === Validated Data (stored as dict for TypedDict compatibility) ===
    patient_info: Optional[dict]
    medical_context: Optional[dict]
    doctor_info: Optional[dict]
    appointment: Optional[dict]
    
    # === Agent Responses ===
    department_response: Optional[str]
    summary_response: Optional[str]
    final_response: Optional[str]
    
    # === Metadata ===
    session_id: str
    current_agent: Optional[str]
    error: Optional[str]
    created_at: str


# ============== State Factory ==============

def create_initial_state(user_query: str, session_id: Optional[str] = None) -> DexterState:
    """Create fresh state with defaults"""
    return DexterState(
        messages=[],
        user_query=user_query,
        intent=None,
        intent_confidence=0.0,
        patient_info=None,
        medical_context=None,   
        doctor_info=None,
        appointment=None,
        department_response=None,
        summary_response=None,
        final_response=None,
        session_id=session_id or str(uuid.uuid4()),
        current_agent=None,
        error=None,
        created_at=datetime.utcnow().isoformat(),
    )