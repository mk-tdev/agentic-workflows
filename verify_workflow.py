from app.graph import app as graph_app
import uuid

def test_workflow():
    thread_id = str(uuid.uuid4())
    config = {"configurable": {"thread_id": thread_id}}
    
    print(f"--- Starting Test with Thread ID: {thread_id} ---")
    
    # Initial query
    initial_state = {
        "query": "Scaffold a simple Python app called weather_tracker",
        "messages": [],
        "plan": [],
        "current_step_index": 0,
        "results": [],
        "status": "started",
        "next_node": ""
    }
    
    print("\n1. Running initial query...")
    try:
        # This should stop before 'executor'
        graph_app.invoke(initial_state, config=config)
    except Exception:
        pass
    
    state = graph_app.get_state(config)
    print(f"Current Status: {state.values.get('status')}")
    print(f"Plan: {state.values.get('plan')}")
    print(f"Next Node: {state.next}")
    
    if "executor" in state.next:
        print("\n2. Approving first step...")
        graph_app.invoke(None, config=config)
        state = graph_app.get_state(config)
        print(f"Current Status: {state.values.get('status')}")
        print(f"Results: {state.values.get('results')}")
        print(f"Next Node: {state.next}")

if __name__ == "__main__":
    # Ensure OPENAI_API_KEY is set or mocked if just testing structure
    # For now, we expect it to fail if no key is set, but we want to see the trace
    try:
        test_workflow()
    except Exception as e:
        print(f"Test failed (likely due to missing API key): {e}")
