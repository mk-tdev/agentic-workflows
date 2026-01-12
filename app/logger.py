import json
import logging
from typing import Any, Dict, List, Optional
from uuid import UUID
from langchain_core.callbacks import BaseCallbackHandler
from langchain_core.messages import BaseMessage
from langchain_core.outputs import LLMResult

# Set up standard logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("agentic-workflow")

class AgenticLogger(BaseCallbackHandler):
    """
    A callback handler that logs LLM prompts and tool calls.
    """
    def __init__(self):
        self.logs: List[Dict[str, Any]] = []

    def on_llm_start(
        self, serialized: Dict[str, Any], prompts: List[str], **kwargs: Any
    ) -> Any:
        for prompt in prompts:
            entry = {"type": "llm_prompt", "content": prompt}
            self.logs.append(entry)
            logger.info(f"LLM Prompt: {prompt[:100]}...")

    def on_chat_model_start(
        self, serialized: Dict[str, Any], messages: List[List[BaseMessage]], **kwargs: Any
    ) -> Any:
        for message_list in messages:
            for message in message_list:
                entry = {"type": "llm_message", "role": message.type, "content": message.content}
                self.logs.append(entry)
                logger.info(f"LLM Message ({message.type}): {message.content[:100]}...")

    def on_llm_end(self, response: LLMResult, **kwargs: Any) -> Any:
        for generations in response.generations:
            for generation in generations:
                entry = {"type": "llm_response", "content": generation.text}
                self.logs.append(entry)
                logger.info(f"LLM Response: {generation.text[:100]}...")

    def on_tool_start(
        self, serialized: Dict[str, Any], input_str: str, **kwargs: Any
    ) -> Any:
        entry = {"type": "tool_call", "tool": serialized.get("name"), "input": input_str}
        self.logs.append(entry)
        logger.info(f"Tool Call: {serialized.get('name')} with {input_str}")

    def on_tool_end(self, output: str, **kwargs: Any) -> Any:
        entry = {"type": "tool_result", "output": output}
        self.logs.append(entry)
        logger.info(f"Tool Result: {output[:100]}...")

    def get_logs(self):
        return self.logs

    def clear_logs(self):
        self.logs = []

# Global instances for simplicity in this demo
agentic_logger = AgenticLogger()
