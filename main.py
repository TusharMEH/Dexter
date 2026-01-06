"""Test the complete Dexter flow"""

import asyncio
from dexter.utils import setup_logging, setup_langsmith
from dexter.state import create_initial_state
from dexter.graph import dexter_graph


async def test_flow():
    # Setup
    setup_logging()
    setup_langsmith()
    
    # Test queries
    queries = [
        # "I have knee pain since yesterday",
        # "My heart beats very fast sometimes",
        "I need to check my thyroid levels"
        # "Hello, good morning!",
    ]
    
    for query in queries:
        print(f"\n{'='*60}")
        print(f"Query: {query}")
        print("="*60)
        
        # Create initial state
        state = create_initial_state(query)
        
        # Run graph
        result = await dexter_graph.ainvoke(state)
        
        print(f"Intent: {result['intent']}")
        print(f"Confidence: {result['intent_confidence']}")
        print(f"Final Response:\n{result['final_response']}")


if __name__ == "__main__":
    asyncio.run(test_flow())