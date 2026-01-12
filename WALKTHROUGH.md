# Walkthrough - Agentic Workflow Demo

I have implemented a simple agentic workflow demonstration using **FastAPI** and **LangGraph**. The application features a router agent, a multi-step planner, and an executor with human-in-the-loop (HITL) support.

## Project Structure

- `app/main.py`: FastAPI server with endpoints for querying, approving steps, and viewing logs.
- `app/graph.py`: LangGraph workflow definition (Router -> Planner -> Executor).
- `app/tools.py`: Custom tools for scaffolding React and Python projects.
- `app/logger.py`: Comprehensive logging for LLM prompts and tool calls.
- `verify_workflow.py`: A script to test the graph logic.

## Key Features

### 1. Router Agent
The router analyzes the user query and determines if it requires a "direct answer" or a "workflow". 

### 2. Multi-Agent Sync & Planning
If a workflow is required, the **Planner Agent** generates a 3-4 step plan. The **Executor Agent** then processes these steps one by one.

### 3. Human-In-The-Loop (HITL)
Execution is automatically paused before each step in the `executor` node. Use the `/approve` endpoint to signal the agent to proceed to the next step.

### 4. Comprehensive Logging
Every LLM prompt, response, and tool call is captured via a custom LangChain callback handler and can be retrieved via the `/logs` endpoint.

## How to Run

1.  **Set Environment Variables**:
    Create a `.env` file with your `OPENAI_API_KEY`.
    ```bash
    cp .env.example .env
    ```

2.  **Start the Server**:
    ```bash
    uvicorn app.main:api --reload
    ```

3.  **Endpoints**:
    - `POST /query`: Send a query (e.g., "Scaffold a React app called my-app").
    - `POST /approve`: Approve the next step in the workflow.
    - `GET /status/{thread_id}`: Check the current state and see if it's awaiting approval.
    - `GET /logs`: View all LLM and tool interaction logs.

## Demo Workflows
The agent is equipped with tools to:
- **Scaffold React Apps**: Creates folder structure with `package.json`, `App.js`, etc.
- **Scaffold Python Apps**: Creates `main.py`, `requirements.txt`, and tests.
- **General File Ops**: Create directories and write files.
