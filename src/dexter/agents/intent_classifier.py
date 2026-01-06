"""
Intent Classifier - Master Agent
Routes patient queries to correct department
"""

from typing import Literal

from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from pydantic import BaseModel, Field

from dexter.config import get_settings
from dexter.state import DexterState
from dexter.utils import get_logger, with_retry, get_fallback_response


# === Output Schema ===
class IntentResult(BaseModel):
    intent: Literal["ortho", "cardio", "endo", "general"] = Field(
        description="Department to route: ortho/cardio/endo/general"
    )
    confidence: float = Field(
        description="Confidence score from 0.0 to 1.0"
    )
    symptoms: list[str] = Field(
        description="List of symptoms extracted from query"
    )
    urgency: Literal["low", "medium", "high", "emergency"] = Field(
        description="Urgency level of the query"
    )


# === Prompt Template ===
INTENT_PROMPT = ChatPromptTemplate.from_messages([
    ("system", """You are a hospital receptionist assistant.
Analyze the patient's query and classify the intent.

Departments:
- ortho: Bones, joints, muscles, fractures, knee pain, back pain, arthritis
- cardio: Heart, chest pain, blood pressure, palpitations, cardiac issues  
- endo: Diabetes, thyroid, hormones, metabolism, sugar levels
- general: Greetings, unclear queries, general questions

{format_instructions}"""),
    ("human", "{user_query}")
])


def get_llm():
    """Get LLM based on provider setting"""
    settings = get_settings()
    
    if settings.llm_provider == "openai":
        from langchain_openai import ChatOpenAI
        return ChatOpenAI(
            api_key=settings.openai_api_key.get_secret_value(),
            model="gpt-4o-mini",
            temperature=0,
            timeout=settings.llm_timeout,
        )
    else:
        from langchain_groq import ChatGroq
        return ChatGroq(
            api_key=settings.groq_api_key.get_secret_value(),
            model="llama-3.1-8b-instant",
            temperature=0,
            timeout=settings.llm_timeout,
        )



@with_retry
async def _call_chain(user_query: str) -> dict:
    """Chain: prompt | llm | parser"""
    
    llm = get_llm()
    parser = JsonOutputParser(pydantic_object=IntentResult)
    
    chain = INTENT_PROMPT | llm | parser
    
    result = await chain.ainvoke({
        "user_query": user_query,
        "format_instructions": parser.get_format_instructions(),
    })
    
    return result


async def classify_intent(state: DexterState) -> dict:
    """Analyze user query and determine intent."""
    logger = get_logger()
    
    logger.info(f"Classifying intent | Query: {state['user_query']}")
    
    try:
        result = await _call_chain(state["user_query"])
        
        logger.info(f"Intent: {result['intent']} | Confidence: {result['confidence']}")
        
        return {
            "intent": result["intent"],
            "intent_confidence": result["confidence"],
            "medical_context": {
                "symptoms": result["symptoms"],
                "urgency": result["urgency"],
                "department": result["intent"],
            },
            "current_agent": "intent_classifier",
        }
        
    except Exception as e:
        logger.error(f"Intent classification failed: {e}")
        fallback = get_fallback_response("intent_classifier", e)
        
        return {
            "intent": fallback["intent"],
            "intent_confidence": fallback["intent_confidence"],
            "error": str(e),
            "current_agent": "intent_classifier",
        }
