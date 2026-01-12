from dotenv import load_dotenv
load_dotenv()

import uuid
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
from app.graph import app as graph_app
from app.logger import agentic_logger
import os


api = FastAPI(title="Agentic Workflow Demo")

class QueryRequest(BaseModel):
    query: str
    thread_id: Optional[str] = None

class ApprovalRequest(BaseModel):
    thread_id: str

@api.post("/query")
async def initial_query(request: QueryRequest):
    thread_id = request.thread_id or str(uuid.uuid4())
    config = {"configurable": {"thread_id": thread_id}}
    
    # Initialize state
    initial_state = {
        "query": request.query,
        "messages": [],
        "plan": [],
        "current_step_index": 0,
        "results": [],
        "status": "started",
        "next_node": ""
    }
    
    # Run the graph until the first interruption or END
    try:
        # Clear logs at start of new query if desired, 
        # but here we keep them for global viewing
        result = graph_app.invoke(initial_state, config=config)
        return {"thread_id": thread_id, "state": result}
    except Exception as e:
        # Check if it was an interruption
        state = graph_app.get_state(config)
        return {"thread_id": thread_id, "state": state.values, "next_action": state.next}

@api.post("/approve")
async def approve_step(request: ApprovalRequest):
    config = {"configurable": {"thread_id": request.thread_id}}
    
    # Get current state to check if we are actually interrupted
    state = graph_app.get_state(config)
    if not state.next:
        return {"message": "No pending approval for this thread.", "state": state.values}
    
    # Continue execution (approval)
    try:
        # We pass None as the input because the node state is already set
        graph_app.invoke(None, config=config)
        new_state = graph_app.get_state(config)
        return {"thread_id": request.thread_id, "state": new_state.values, "next_action": new_state.next}
    except Exception as e:
        return {"error": str(e)}

@api.get("/status/{thread_id}")
async def get_status(thread_id: str):
    config = {"configurable": {"thread_id": thread_id}}
    state = graph_app.get_state(config)
    return {"thread_id": thread_id, "state": state.values, "next_action": state.next}

@api.get("/logs")
async def get_logs():
    return {"logs": agentic_logger.get_logs()}

@api.post("/logs/clear")
async def clear_logs():
    agentic_logger.clear_logs()
    return {"message": "Logs cleared."}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(api, host="0.0.0.0", port=9001)
