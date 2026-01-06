"""
Fallback Mechanism for Agent Failures
- Returns safe default responses when agents fail
- Logs failures for debugging
"""

from dexter.utils.logging import get_logger


FALLBACK_RESPONSES = {
    "intent_classifier": {
        "intent": "unknown",
        "intent_confidence": 0.0,
        "message": "I'm having trouble understanding your request. Could you please rephrase?",
    },
    "ortho": {
        "message": "Our orthopedics department is currently unavailable. Please call reception at 1800-XXX-XXXX.",
    },
    "cardio": {
        "message": "Our cardiology department is currently unavailable. Please call reception at 1800-XXX-XXXX.",
    },
    "endo": {
        "message": "Our endocrinology department is currently unavailable. Please call reception at 1800-XXX-XXXX.",
    },
    "summarizer": {
        "message": "I apologize, but I couldn't process your request completely. Please try again or contact reception.",
    },
}


def get_fallback_response(agent_name: str, error: Exception = None) -> dict:
    """
    Get fallback response for failed agent.
    
    Usage:
        response = get_fallback_response("ortho", error=e)
    """
    logger = get_logger()
    
    logger.error(f"Agent '{agent_name}' failed: {str(error)}")
    
    fallback = FALLBACK_RESPONSES.get(agent_name, {
        "message": "Something went wrong. Please try again later.",
    })
    
    fallback["is_fallback"] = True
    fallback["failed_agent"] = agent_name
    
    return fallback