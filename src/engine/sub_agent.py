import os
import logging
from typing import Any, Dict
from langchain_openai import ChatOpenAI
from langgraph.prebuilt import create_react_agent
from src.engine.config_parser import OpenClawConfig
from src.tools.search import web_search
from src.tools.database import search_supabase_vector_db
from src.tools.polymarket import (
    get_short_term_markets,
    get_market_odds,
    get_wallet_balance,
    get_arbitrage_scan,
    place_order as polymarket_place_order,
)

logger = logging.getLogger("openclaw.sub_agent")

TOOL_REGISTRY = {
    # General
    "web.search":                           web_search,
    "supabase.read":                        search_supabase_vector_db,
    # Polymarket — matches permission keys in agents/polymarket_prediction/manifest.json
    "polymarket.get_short_term_markets":    get_short_term_markets,
    "polymarket.get_market_odds":           get_market_odds,
    "polymarket.get_wallet_balance":        get_wallet_balance,
    "polymarket.get_arbitrage_scan":        get_arbitrage_scan,
    "polymarket.place_order":               polymarket_place_order,
}

class SubAgent:
    def __init__(self, agent_name: str, root_dir: str):
        self.agent_name = agent_name
        self.config = OpenClawConfig(root_dir)
        agent_config = self.config.get_agent_config(agent_name)
        
        self.manifest = agent_config["manifest"]
        self.skill = agent_config["skill"]
        
        # Determine model
        model_name = self.skill["metadata"].get("model", "glm-4")
        api_key = os.environ.get("GLM_API_KEY")
        base_url = os.environ.get("GLM_BASE_URL", "https://open.bigmodel.cn/api/paas/v4/")
        
        # Intelligent fallback to OpenAI if GLM configuration isn't present
        if not api_key:
            logger.warning(f"GLM_API_KEY not found. Falling back to OpenAI for '{self.agent_name}'.")
            self.llm = ChatOpenAI(model="gpt-4o", temperature=0.3)
        else:
            self.llm = ChatOpenAI(
                model=model_name, 
                api_key=api_key, 
                base_url=base_url,
                temperature=0.3
            )
            
        # Discover and dynamically bind tools requested in manifest.json
        self.tools = []
        for perm in self.manifest.get("permissions", []):
            if perm in TOOL_REGISTRY:
                self.tools.append(TOOL_REGISTRY[perm])
            else:
                logger.warning(f"Requested permission/tool '{perm}' not found in registry.")
                
        # Inject the parsed markdown as the agent's system prompt payload
        self.system_prompt = self.skill["prompt"]
        
        # Init standard LangGraph ReAct execution behavior
        self.agent_executor = create_react_agent(
            self.llm, 
            tools=self.tools,
            state_modifier=self.system_prompt
        )
        
        max_iter = self.manifest.get("guardrails", {}).get("max_iterations", 3)
        logger.info(f"Sub-Agent '{self.agent_name}' initialized with {len(self.tools)} tools. Max iterations loop: {max_iter}")

    def execute(self, instruction: str) -> str:
        """Runs the LangGraph agent executor."""
        logger.info(f"Sub-Agent '{self.agent_name}' executing instruction: {instruction}")
        
        try:
            # Calculate recursion depth explicitly per guardrails.md
            # LangGraph operates on steps (generations + tool calls), so iterations * 3
            max_iter = self.manifest.get("guardrails", {}).get("max_iterations", 3)
            recursion_limit = max_iter * 3 + 2
            
            result = self.agent_executor.invoke(
                {"messages": [("user", instruction)]},
                {"recursion_limit": recursion_limit}
            )
            
            # Calculate total tokens from messages metadata
            total_tokens = 0
            for msg in result["messages"]:
                if hasattr(msg, "response_metadata"):
                    usage = msg.response_metadata.get("token_usage", {})
                    total_tokens += usage.get("total_tokens", 0)
            
            # GLM / Other model cost estimate (placeholder: $0.01 / 1k tokens)
            cost = (total_tokens / 1000) * 0.01
            
            logger.info(
                f"Sub-Agent '{self.agent_name}' execution finished.",
                extra={"extra_data": {
                    "token_usage": total_tokens,
                    "cost_usd": round(cost, 6)
                }}
            )
            
            final_msg = result["messages"][-1]
            return final_msg.content
        except Exception as e:
            logger.error(f"Sub-Agent Execution interrupted: {str(e)}")
            return f"Agent Error or Guardrail Iteration Limit Reached: {str(e)}"
