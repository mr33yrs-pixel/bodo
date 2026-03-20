import os
import json
import asyncio
from fastapi import FastAPI, WebSocket
from fastapi.middleware.cors import CORSMiddleware
from src.engine.config_parser import OpenClawConfig

app = FastAPI(title="OpenClaw Execution Engine API")

# Add CORS so the dashboard/index.html can communicate with this API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/api/health")
async def health_check():
    return {"status": "Soul Orchestrator is operational"}

from pydantic import BaseModel
class QueryRequest(BaseModel):
    query: str
    session_id: str = "telegram_default_session"

@app.post("/api/ask")
async def ask_orchestrator(request: QueryRequest):
    """
    Endpoint for external frontends like Telegram Bots to interact with the Orchestrator.
    """
    try:
        # Lazy load to avoid keeping it in memory if only websocket is used
        from src.engine.orchestrator import Orchestrator
        import os
        root_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        soul = Orchestrator(root_dir)
        
        reply = soul.process(request.query, request.session_id)
        return {"status": "success", "reply": reply}
    except Exception as e:
        return {"status": "error", "message": str(e)}

@app.websocket("/ws/logs")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    log_file = os.environ.get("TEMP", "C:/tmp") + "/openclaw/logs/session.jsonl"
    
    # Simple tailing logic for the websocket
    try:
        # If file doesn't exist yet, wait
        while not os.path.exists(log_file):
            await asyncio.sleep(1)
            
        with open(log_file, "r", encoding="utf-8") as f:
            # Go to the end of the file
            f.seek(0, 2)
            while True:
                line = f.readline()
                if not line:
                    await asyncio.sleep(0.5)
                    continue
                try:
                    data = json.loads(line)
                    await websocket.send_json(data)
                except json.JSONDecodeError:
                    pass
    except Exception as e:
        await websocket.close(code=1000, reason=str(e))

if __name__ == "__main__":
    import uvicorn
    # Bound to local host only for security per guardrails.md
    uvicorn.run("src.api.server:app", host="127.0.0.1", port=8080, reload=True)
