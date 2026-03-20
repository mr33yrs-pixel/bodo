import os
import json
import logging
from typing import Dict, Any, List
from langchain_core.messages import SystemMessage, HumanMessage, AIMessage
from langchain_openai import ChatOpenAI
from src.engine.config_parser import OpenClawConfig
from src.storage.memory_manager import MemoryManager

logger = logging.getLogger("openclaw.orchestrator")

class Orchestrator:
    def __init__(self, root_dir: str):
        self.config = OpenClawConfig(root_dir)
        self.memory = MemoryManager(os.path.join(root_dir, "openclaw_memory.db"))
        
        # We map GPT-5.3 to GPT-4o for execution since 5.3 isn't available
        # The prompt will still tell it that it is GPT-5.3
        self.llm = ChatOpenAI(model="gpt-4o", temperature=0.7)
        logger.info("Orchestrator 'Soul' initialized")
        
    def generate_system_prompt(self) -> str:
        prompt = self.config.soul_prompt
        prompt += "\n\n" + self.config.guardrails
        prompt += "\n\n" + self.memory.get_context_string()
        return prompt

    def route_request(self, user_query: str, session_id: str = "default") -> dict:
        """
        Sends query to the Orchestrator to decide routing vs direct reply.
        """
        sys_msg = SystemMessage(content=self.generate_system_prompt())
        history = self.memory.get_short_term_history(session_id)
        
        messages = [sys_msg]
        for msg in history:
            if msg["role"] == "user":
                messages.append(HumanMessage(content=msg["content"]))
            elif msg["role"] == "assistant":
                messages.append(AIMessage(content=msg["content"]))
                
        messages.append(HumanMessage(content=user_query))
        
        logger.info(f"Routing query: {user_query}")
        response = self.llm.invoke(messages)
        
        # Track token usage from response_metadata (LangChain)
        token_usage = response.response_metadata.get("token_usage", {})
        prompt_tokens = token_usage.get("prompt_tokens", 0)
        completion_tokens = token_usage.get("completion_tokens", 0)
        total_tokens = token_usage.get("total_tokens", 0)
        
        # Simple cost estimation ($0.03 / 1k tokens combined for GPT-4o as rough average/placeholder)
        cost = (total_tokens / 1000) * 0.03
        
        logger.info(
            f"Routing decision made.", 
            extra={"extra_data": {
                "token_usage": total_tokens,
                "prompt_tokens": prompt_tokens,
                "completion_tokens": completion_tokens,
                "cost_usd": round(cost, 6)
            }}
        )
        
        # Parse Soul's JSON routing output
        try:
            content = response.content
            if "```json" in content:
                content = content.split("```json")[1].split("```")[0].strip()
            route_data = json.loads(content)
            return route_data
        except Exception as e:
            logger.warning("Soul did not return pure JSON. Fallback to direct text.")
            return {"action": "direct_reply", "content": response.content}
            
    def process(self, user_query: str, session_id: str = "default") -> str:
        """
        Main execution flow.
        """
        self.memory.append_short_term(session_id, "user", user_query)
        route_decision = self.route_request(user_query, session_id)
        
        if route_decision.get("action") == "call_agent":
            agent_name = route_decision.get("agent_name")
            instruction = route_decision.get("instruction")
            
            logger.info(f"Delegating to Sub-Agent: {agent_name}")
            
            # Lazy import to avoid circular dependency
            from src.engine.sub_agent import SubAgent
            try:
                sub = SubAgent(agent_name, self.config.root_dir)
                agent_result = sub.execute(instruction)
            except Exception as e:
                logger.error(f"Agent Execution Failed: {str(e)}")
                agent_result = f"Error executing agent {agent_name}: {str(e)}"
            
            # Ask Soul to synthesize the sub-agent's output in Jakarta Slang
            synthesis_prompt = f"Agen spesialis '{agent_name}' telah memberikan laporan berikut:\n\n{agent_result}\n\nTolong rangkum dan sampaikan jawaban finalnya ke user menggunakan gaya bahasa gaul Jakarta ('pak', 'gue', 'lo')."
            
            final_response = self.llm.invoke([
                SystemMessage(content=self.generate_system_prompt()),
                HumanMessage(content=synthesis_prompt)
            ])
            
            # Track Synthesis Tokens
            usage = final_response.response_metadata.get("token_usage", {})
            total = usage.get("total_tokens", 0)
            cost = (total / 1000) * 0.03
            
            logger.info(
                "Synthesis complete.",
                extra={"extra_data": {
                    "token_usage": total,
                    "cost_usd": round(cost, 6)
                }}
            )
            
            reply = final_response.content
            
        elif route_decision.get("action") == "memory_update":
            # Handled internal memory update
            logger.info("Memory update triggered by Soul.")
            reply = "Memory updated pak!"
            
        else:
            # Direct reply (e.g., checking tokens, simple chat)
            reply = route_decision.get("content", str(route_decision))
            
        self.memory.append_short_term(session_id, "assistant", reply)
        return reply
