import operator
from typing import Annotated, List, TypedDict, Union, Dict, Any
from dotenv import load_dotenv
load_dotenv()
from langchain_openai import ChatOpenAI

from langchain_core.messages import BaseMessage, HumanMessage, AIMessage
from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver
from app.tools import scaffold_react_app, scaffold_python_app, write_file, create_directory
from app.logger import agentic_logger

# Define the state
class AgentState(TypedDict):
    query: str
    messages: Annotated[List[BaseMessage], operator.add]
    plan: List[str]
    current_step_index: int
    results: List[str]
    status: str
    next_node: str

# Initialize the LLM with callbacks for logging
llm = ChatOpenAI(model="gpt-4o", callbacks=[agentic_logger])

# Node: Router
def router_node(state: AgentState):
    query = state["query"]
    prompt = f"Decide if the following query requires a multi-step 'workflow' or a simple 'direct_answer'. Query: {query}. Respond with only 'workflow' or 'direct_answer'."
    response = llm.invoke([HumanMessage(content=prompt)])
    decision = response.content.strip().lower()
    
    if "workflow" in decision:
        return {"next_node": "planner", "status": "planning"}
    else:
        return {"next_node": "direct_answer", "status": "responding"}

# Node: Direct Answer
def direct_answer_node(state: AgentState):
    query = state["query"]
    response = llm.invoke([HumanMessage(content=query)])
    return {"messages": [response], "status": "completed", "next_node": END}

# Node: Planner
def planner_node(state: AgentState):
    query = state["query"]
    prompt = f"Create a multi-step plan (3-4 steps) to fulfill this request: {query}. Each step should be a clear action. Respond with a JSON list of strings."
    response = llm.invoke([HumanMessage(content=prompt)])
    
    # Simple extraction for demo purposes
    try:
        import json
        # Try to find JSON list in the response
        content = response.content
        start = content.find("[")
        end = content.rfind("]") + 1
        if start != -1 and end != -1:
            plan = json.loads(content[start:end])
        else:
            plan = [step.strip() for step in content.split("\n") if step.strip()]
    except:
        plan = ["Step 1: Analyze", "Step 2: Implement", "Step 3: Verify"]
        
    return {"plan": plan, "current_step_index": 0, "next_node": "executor", "status": "awaiting_approval"}

# Node: Executor
def executor_node(state: AgentState):
    idx = state["current_step_index"]
    plan = state["plan"]
    
    if idx >= len(plan):
        return {"status": "completed", "next_node": END}
    
    step = plan[idx]
    # In a real app, we'd use tool-calling LLM here. For demo, we'll let the LLM decide which tool to call based on the step.
    # But to keep it simple and robust for the demo, we'll bind tools.
    llm_with_tools = llm.bind_tools([scaffold_react_app, scaffold_python_app, write_file, create_directory])
    
    prompt = f"Execute the following step of the plan: {step}. The overall query was: {state['query']}"
    response = llm_with_tools.invoke([HumanMessage(content=prompt)])
    
    # Process tool calls
    results = []
    if response.tool_calls:
        for tool_call in response.tool_calls:
            # Manually map tools for the demo
            tool_name = tool_call["name"]
            args = tool_call["args"]
            if tool_name == "scaffold_react_app":
                res = scaffold_react_app.invoke(args)
            elif tool_name == "scaffold_python_app":
                res = scaffold_python_app.invoke(args)
            elif tool_name == "write_file":
                res = write_file.invoke(args)
            elif tool_name == "create_directory":
                res = create_directory.invoke(args)
            else:
                res = f"Unknown tool: {tool_name}"
            results.append(res)
    else:
        results.append(response.content)

    return {
        "results": [str(results)],
        "current_step_index": idx + 1,
        "next_node": "executor" if idx + 1 < len(plan) else END,
        "status": "awaiting_approval" if idx + 1 < len(plan) else "completed"
    }

# Build the graph
workflow = StateGraph(AgentState)

workflow.add_node("router", router_node)
workflow.add_node("planner", planner_node)
workflow.add_node("executor", executor_node)
workflow.add_node("direct_answer", direct_answer_node)

workflow.set_entry_point("router")

def route_next(state: AgentState):
    return state["next_node"]

workflow.add_conditional_edges("router", route_next)
workflow.add_edge("planner", "executor")

# We want to interrupt BEFORE each executor step (including the first one)
# So we add an edge from planner to executor, but we'll interrupt on the executor node.

workflow.add_conditional_edges("executor", route_next)

# Checkpointing for HITL
memory = MemorySaver()
app = workflow.compile(checkpointer=memory, interrupt_before=["executor"])
