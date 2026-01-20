from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import List, Dict
from app.llm import LLM
from app.routes import route_query

app = FastAPI(title="AI Chatbot (OpenAI)")

# CORS (React)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

llm = LLM()

# ---------- MODELS ----------
@app.get("/")
def root():
    return {"status": "API running"}

class ChatIn(BaseModel):
    message: str
    history: List[Dict] = Field(default_factory=list)

class ChatOut(BaseModel):
    reply: str
    source: str  # tool | llm

# ---------- CHAT ENDPOINT ----------

@app.post("/chat", response_model=ChatOut)
async def chat(inp: ChatIn):
    # 1️⃣ Try tools first
    tool_answer = await route_query(inp.message)
    if tool_answer:
        return ChatOut(reply=tool_answer, source="tool")

    # 2️⃣ LLM fallback (ChatGPT-style)
    messages = [
        {
            "role": "system",
            "content": (
                "You are a professional AI assistant like ChatGPT. "
                "You can generate code, explain concepts, analyze text, "
                "and respond clearly. Use Roman Urdu if user uses it."
            ),
        }
    ]

    # safe history
    for h in inp.history[-10:]:
        if "role" in h and "content" in h:
            messages.append(h)

    messages.append({"role": "user", "content": inp.message})

    reply = llm.chat(messages)
    return ChatOut(reply=reply, source="llm")
from app.config import settings
print("OpenAI Key:", settings.OPENAI_API_KEY[:8], "...")
