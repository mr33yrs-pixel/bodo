import os
import sys
import argparse
from dotenv import load_dotenv
from src.engine.orchestrator import Orchestrator
from src.utils.logger import setup_logger
from src.engine.config_parser import OpenClawConfig

def main():
    # Load environment variables (API keys)
    load_dotenv()
    
    parser = argparse.ArgumentParser(description="OpenClaw Engine Runner")
    parser.add_argument("--query", type=str, help="Single query to send to Soul Orchestrator", default=None)
    parser.add_argument("--agent", type=str, help="Bypass routing: Test a specific sub-agent directly")
    
    args = parser.parse_args()
    
    # Identify project root purely based on file structure
    root_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    
    config = OpenClawConfig(root_dir)
    logger = setup_logger(config.config.get("logging", {}))
    
    logger.info("Initializing OpenClaw Execution Engine...")
    
    # Sub-agent testing mode (as referenced in DEPLOY.md for crons)
    if args.agent:
        logger.info(f"Direct bypass testing Sub-Agent: {args.agent}")
        from src.engine.sub_agent import SubAgent
        try:
            agent = SubAgent(args.agent, root_dir)
            
            query = args.query if args.query else "Perform your standard operational sweep."
            result = agent.execute(query)
            
            print(f"\n[Sub-Agent '{args.agent}' Final Result]\n{result}\n")
        except Exception as e:
            logger.error(f"Failed to run agent {args.agent}: {e}")
            print(f"Error: {e}")
        return

    # Normal Orchestrator mode
    try:
        soul = Orchestrator(root_dir)
        
        # Start Automation Scheduler
        config = soul.config.config
        if config.get("automation", {}).get("cron_enabled", True):
            from src.engine.scheduler import start_scheduler
            _scheduler = start_scheduler()
            
    except Exception as e:
        logger.critical(f"Failed to boot Soul: {e}")
        print(f"Boot error: {e}")
        return
        
    print("\n--- OpenClaw Soul Initialized (GPT-5.3 Schema) ---")
    print("Type 'exit' or 'quit' to terminate.\n")
    
    session_id = "cli_local_session"
    
    # If a query was passed directly via CLI arguments
    if args.query:
        print(f"[You (pak)]: {args.query}")
        print("[Soul]: Thinking...")
        response = soul.process(args.query, session_id)
        print(f"\n[Soul]: {response}\n")
        return

    # Interactive Chat Loop
    while True:
        try:
            user_input = input("[You (pak)]: ")
            if user_input.strip().lower() in ['exit', 'quit']:
                print("\nShutting down Soul. Goodbye!")
                break
                
            if not user_input.strip():
                continue
                
            print("[Soul]: Processing via routing...")
            response = soul.process(user_input, session_id)
            print(f"\n[Soul]: {response}\n")
        except KeyboardInterrupt:
            print("\nShutting down Soul. Goodbye!")
            break
        except Exception as e:
            logger.error(f"Runtime error in process loop: {e}")
            print(f"\n[System Error]: {e}\n")

if __name__ == "__main__":
    main()
