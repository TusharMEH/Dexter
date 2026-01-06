# Dexter - Multi-Agent Hospital Receptionist

A production-grade multi-agent system built with LangGraph that simulates an intelligent hospital receptionist. The system demonstrates how multiple specialized AI agents collaborate to handle complex healthcare workflows through orchestration, routing, and state management.

---

## Table of Contents

- [Overview](#overview)
- [Architecture](#architecture)
- [Features](#features)
- [Project Structure](#project-structure)
- [Installation](#installation)
- [Configuration](#configuration)
- [Usage](#usage)
- [Agents](#agents)
- [State Management](#state-management)
- [Production Utilities](#production-utilities)
- [LangGraph Studio](#langgraph-studio)
- [Future Enhancements](#future-enhancements)

---

## Overview

Dexter is an AI-powered hospital receptionist that:
- Understands patient queries using natural language processing
- Classifies intent and routes to appropriate medical departments
- Provides helpful guidance for orthopedics, cardiology, and endocrinology
- Returns patient-friendly responses with appropriate medical disclaimers

---

## Architecture

### High-Level Flow

```
┌─────────────────────────────────────────────────────────────┐
│                      User Query                             │
│                 "I have knee pain"                          │
└─────────────────────────┬───────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────────┐
│                  Intent Classifier                          │
│              (Master Agent / Router)                        │
│                                                             │
│  • Analyzes query                                           │
│  • Extracts symptoms                                        │
│  • Determines department: ortho/cardio/endo/general         │
│  • Assigns confidence score                                 │
└─────────────────────────┬───────────────────────────────────┘
                          ↓
            ┌─────────────┼─────────────┐
            ↓             ↓             ↓
┌───────────────┐ ┌───────────────┐ ┌───────────────┐
│  Ortho Agent  │ │ Cardio Agent  │ │  Endo Agent   │
│               │ │               │ │               │
│ Bones, Joints │ │ Heart, Blood  │ │ Diabetes,     │
│ Muscles       │ │ Pressure      │ │ Thyroid       │
└───────┬───────┘ └───────┬───────┘ └───────┬───────┘
        └─────────────────┼─────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────────┐
│                     Summarizer                              │
│                                                             │
│  • Collates department response                             │
│  • Creates patient-friendly message                         │
│  • Adds medical disclaimers                                 │
└─────────────────────────┬───────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────────┐
│                   Final Response                            │
└─────────────────────────────────────────────────────────────┘
```

### Graph Visualization

```
        ┌──────────────────┐
        │      START       │
        └────────┬─────────┘
                 ↓
        ┌──────────────────┐
        │ Intent Classifier│
        └────────┬─────────┘
                 ↓
        ┌──────────────────┐
        │     Router       │
        └────────┬─────────┘
                 ↓
    ┌────────────┼────────────┐
    ↓            ↓            ↓
┌───────┐  ┌─────────┐  ┌─────────┐
│ Ortho │  │ Cardio  │  │  Endo   │
└───┬───┘  └────┬────┘  └────┬────┘
    └────────────┼────────────┘
                 ↓
        ┌──────────────────┐
        │   Summarizer     │
        └────────┬─────────┘
                 ↓
        ┌──────────────────┐
        │       END        │
        └──────────────────┘
```

---

## Features

| Category | Feature | Description |
|----------|---------|-------------|
| **Orchestration** | LangGraph | Multi-agent workflow management |
| **Routing** | Conditional Edges | Intent-based department routing |
| **Observability** | LangSmith | Full tracing and monitoring |
| **Resilience** | Retry Mechanism | Exponential backoff on failures |
| **Safety** | Fallback Responses | Graceful degradation |
| **Flexibility** | Dual LLM Support | Groq and OpenAI providers |
| **Logging** | Structured Logs | File and console output |
| **Visualization** | LangGraph Studio | Real-time graph execution |

---

## Project Structure

```
dexter/
├── .env                        # Environment variables (secrets)
├── .env.example                # Environment template
├── .gitignore                  # Git ignore rules
├── pyproject.toml              # Dependencies and build config
├── langgraph.json              # LangGraph server config
├── main.py                     # Test script
├── logs/                       # Log files
└── src/
    └── dexter/
        ├── __init__.py
        ├── config.py           # Pydantic Settings configuration
        ├── state.py            # DexterState schema
        ├── prompts.py          # Centralized LLM prompts
        ├── graph.py            # LangGraph orchestration
        ├── agents/
        │   ├── __init__.py
        │   ├── intent_classifier.py   # Master agent (router)
        │   ├── ortho_agent.py         # Orthopedics department
        │   ├── cardio_agent.py        # Cardiology department
        │   ├── endo_agent.py          # Endocrinology department
        │   └── summarizer.py          # Response summarizer
        └── utils/
            ├── __init__.py
            ├── logging.py      # Logging configuration
            ├── retry.py        # Retry with backoff
            ├── fallback.py     # Fallback responses
            └── observability.py # LangSmith setup
```

---

## Installation

### Prerequisites

- Python 3.11+
- uv (Python package manager)

### Setup

```bash
# Clone the repository
git clone <repository-url>
cd dexter

# Create virtual environment
uv venv

# Activate virtual environment
# Windows PowerShell:
.\.venv\Scripts\Activate.ps1
# Linux/Mac:
source .venv/bin/activate

# Install dependencies
uv sync
```

---

## Configuration

### Environment Variables

Create a `.env` file in the project root:

```env
# LLM Provider (groq or openai)
LLM_PROVIDER=groq

# Groq
GROQ_API_KEY=your-groq-api-key

# OpenAI (optional)
OPENAI_API_KEY=your-openai-api-key

# LangSmith Observability
LANGCHAIN_API_KEY=your-langsmith-api-key
LANGCHAIN_TRACING_V2=true
LANGCHAIN_PROJECT=dexter

# Application
APP_ENV=development
LOG_LEVEL=DEBUG
```

### Configuration Options

| Variable | Description | Default |
|----------|-------------|---------|
| `LLM_PROVIDER` | LLM provider (groq/openai) | groq |
| `LLM_TIMEOUT` | LLM request timeout (seconds) | 60 |
| `AGENT_TIMEOUT` | Agent timeout (seconds) | 30 |
| `MAX_RETRIES` | Max retry attempts | 3 |
| `RETRY_DELAY` | Initial retry delay (seconds) | 1.0 |

---

## Usage

### Run with Python

```python
import asyncio
from dexter.state import create_initial_state
from dexter.graph import dexter_graph

async def main():
    state = create_initial_state("I have knee pain")
    result = await dexter_graph.ainvoke(state)
    print(result["final_response"])

asyncio.run(main())
```

### Run with LangGraph Studio

```bash
uv run langgraph dev
```

Open the LangSmith Studio URL to visualize and test the graph.

### Test Script

```bash
uv run python main.py
```

---

## Agents

### Intent Classifier (Master Agent)

**Purpose:** Analyzes user queries and routes to appropriate department.

**Output:**
```json
{
    "intent": "ortho",
    "confidence": 0.95,
    "symptoms": ["knee pain"],
    "urgency": "medium"
}
```

**Routing Logic:**
| Intent | Routes To |
|--------|-----------|
| ortho | Orthopedics Agent |
| cardio | Cardiology Agent |
| endo | Endocrinology Agent |
| general | Summarizer (direct) |
| unknown | Summarizer (fallback) |

### Department Agents

| Agent | Handles |
|-------|---------|
| **Ortho Agent** | Bones, joints, muscles, fractures, arthritis |
| **Cardio Agent** | Heart, chest pain, blood pressure, palpitations |
| **Endo Agent** | Diabetes, thyroid, hormones, metabolism |

### Summarizer

**Purpose:** Creates final patient-friendly response with:
- Warm greeting
- Department guidance
- Next steps
- Medical disclaimer

---

## State Management

### DexterState Schema

```python
class DexterState(TypedDict):
    # Conversation
    messages: Annotated[list, add_messages]
    user_query: str
    
    # Intent Classification
    intent: Optional[Literal["ortho", "cardio", "endo", "general", "unknown"]]
    intent_confidence: float
    
    # Medical Data
    patient_info: Optional[dict]
    medical_context: Optional[dict]
    
    # Responses
    department_response: Optional[str]
    final_response: Optional[str]
    
    # Metadata
    session_id: str
    current_agent: Optional[str]
    error: Optional[str]
```

### State Flow

```
create_initial_state()
        ↓
Intent Classifier adds:
    → intent, intent_confidence, medical_context
        ↓
Department Agent adds:
    → department_response
        ↓
Summarizer adds:
    → final_response
```

---

## Production Utilities

### Retry Mechanism

```python
@with_retry
async def _call_chain(query: str) -> dict:
    # Automatically retries with exponential backoff
    # Max retries and delay configurable via .env
```

### Fallback Responses

When agents fail, safe default responses are returned:

```python
FALLBACK_RESPONSES = {
    "intent_classifier": {
        "intent": "unknown",
        "message": "I'm having trouble understanding..."
    },
    "ortho": {
        "message": "Our orthopedics department is currently unavailable..."
    }
}
```

### Logging

```
2024-12-03 14:30:00 | INFO | Classifying intent | Query: I have knee pain
2024-12-03 14:30:01 | INFO | Intent: ortho | Confidence: 0.95
2024-12-03 14:30:01 | INFO | Routing based on intent: ortho
2024-12-03 14:30:02 | INFO | Ortho agent completed
2024-12-03 14:30:03 | INFO | Summarizer completed
```

---

## LangGraph Studio

### Setup

```json
// langgraph.json
{
    "graphs": {
        "dexter": "./src/dexter/graph.py:dexter_graph"
    },
    "env": ".env",
    "dependencies": ["."]
}
```

### Run

```bash
uv run langgraph dev
```

### Features

- Real-time graph visualization
- Node-by-node state inspection
- Input/Output for each agent
- Execution timing and token usage

---

## Future Enhancements

### Pattern 2: Parallel Agents

Handle multi-department queries:

```
"I have knee pain AND chest tightness"
        ↓
Intent Classifier (detects both)
        ↓
    ┌───┴───┐
    ↓       ↓
  Ortho   Cardio   ← Run in parallel
    ↓       ↓
    └───┬───┘
        ↓
   Summarizer (combines both)
```

### Pattern 3: Agent Handoff

Sequential sub-agent collaboration:

```
"I have joint pain, could it be related to my diabetes?"
        ↓
Ortho Agent → needs Endo input → Endo Agent
        ↓
Summarizer (combines insights)
```

### Additional Features

- [ ] Memory/Checkpointing (conversation persistence)
- [ ] Rate limiting
- [ ] Input sanitization
- [ ] Guardrails (input/output safety filters)
- [ ] FastAPI server with health checks
- [ ] More departments (neurology, dermatology, etc.)

---

## Tech Stack

| Component | Technology |
|-----------|------------|
| Orchestration | LangGraph |
| LLM Framework | LangChain |
| LLM Providers | Groq, OpenAI |
| Observability | LangSmith |
| Validation | Pydantic |
| Package Manager | uv |
| Logging | Python logging |

---

## License

MIT License

---

## Acknowledgments

Built as a learning project to understand multi-agent orchestration, production patterns, and LangGraph capabilities.