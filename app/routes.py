from fastapi import APIRouter
from fastapi.responses import StreamingResponse
from app.schemas import ChatRequest, ChatResponse
from app.llm import chat_completion, chat_completion_stream
import asyncio
router = APIRouter()

@router.post("/chat", response_model=ChatResponse)
def chat(req: ChatRequest):
    messages = [{"role": "system", "content": "You are a helpful AI assistant."}]
    messages.extend(req.history)
    messages.append({"role": "user", "content": req.message})

    reply = chat_completion(messages)
    return {"reply": reply}
@router.post("/chat/stream")
async def chat_stream(req: dict):
    messages = [
        {"role": "system", "content": "You are a helpful AI assistant."},
        {"role": "user", "content": req["message"]}
    ]

    async def event_generator():
        try:
            for token in chat_completion_stream(messages):
                yield f"data: {token}\n\n"
                await asyncio.sleep(0)
            yield "data: [DONE]\n\n"
        except Exception as e:
            yield f"data: ERROR: {str(e)}\n\n"

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
        },
    )
