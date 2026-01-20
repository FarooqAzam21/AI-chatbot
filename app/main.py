from fastapi import FastAPI, Request, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
import httpx
import json
import asyncio
import uuid
from app.tools.web_search import get_live_results
from app.database import engine, Base, get_db
from app import models, auth

# Initialize Database
Base.metadata.create_all(bind=engine)

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

OLLAMA_URL = "http://localhost:11434/api/generate"

# --- Authentication Endpoints ---

@app.post("/register")
async def register(db: Session = Depends(get_db), form_data: OAuth2PasswordRequestForm = Depends()):
    user = db.query(models.User).filter(models.User.username == form_data.username).first()
    if user:
        raise HTTPException(status_code=400, detail="Username already registered")
    
    hashed_password = auth.get_password_hash(form_data.password)
    new_user = models.User(username=form_data.username, hashed_password=hashed_password)
    db.add(new_user)
    db.commit()
    return {"message": "User created successfully"}

@app.post("/login")
async def login(db: Session = Depends(get_db), form_data: OAuth2PasswordRequestForm = Depends()):
    user = db.query(models.User).filter(models.User.username == form_data.username).first()
    if not user or not auth.verify_password(form_data.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Incorrect username or password")
    
    access_token = auth.create_access_token(data={"sub": user.username})
    return {"access_token": access_token, "token_type": "bearer"}

# --- Chat History Endpoints ---

@app.get("/sessions")
async def get_sessions(current_user: models.User = Depends(auth.get_current_user), db: Session = Depends(get_db)):
    sessions = db.query(models.ChatSession).filter(models.ChatSession.user_id == current_user.id).order_by(models.ChatSession.created_at.desc()).all()
    return [{"id": s.id, "title": s.title, "created_at": s.created_at} for s in sessions]

@app.get("/sessions/{session_id}/messages")
async def get_messages(session_id: str, current_user: models.User = Depends(auth.get_current_user), db: Session = Depends(get_db)):
    session = db.query(models.ChatSession).filter(models.ChatSession.id == session_id, models.ChatSession.user_id == current_user.id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    messages = db.query(models.ChatMessage).filter(models.ChatMessage.session_id == session_id).order_by(models.ChatMessage.timestamp.asc()).all()
    return [{"id": m.id, "role": m.role, "content": m.content} for m in messages]

@app.delete("/sessions/{session_id}")
async def delete_session(session_id: str, current_user: models.User = Depends(auth.get_current_user), db: Session = Depends(get_db)):
    session = db.query(models.ChatSession).filter(models.ChatSession.id == session_id, models.ChatSession.user_id == current_user.id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    db.delete(session)
    db.commit()
    return {"message": "Session deleted"}

# --- Feedback Endpoint ---

@app.post("/feedback")
async def submit_feedback(
    req: Request,
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(get_db)
):
    body = await req.json()
    message_id = body.get("message_id")
    rating = body.get("rating")  # 1 or -1
    
    if rating not in [1, -1]:
        raise HTTPException(status_code=400, detail="Rating must be 1 or -1")
    
    # Check if feedback already exists
    existing = db.query(models.MessageFeedback).filter(
        models.MessageFeedback.message_id == message_id,
        models.MessageFeedback.user_id == current_user.id
    ).first()
    
    if existing:
        existing.rating = rating
    else:
        feedback = models.MessageFeedback(
            message_id=message_id,
            user_id=current_user.id,
            rating=rating
        )
        db.add(feedback)
    
    db.commit()
    return {"message": "Feedback recorded"}

# --- Chat Stream ---

@app.post("/chat/stream")
async def chat_stream(
    req: Request, 
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(get_db)
):
    try:
        body = await req.json()
        prompt = body.get("message", "")
        use_search = body.get("search", False)
        session_id = body.get("session_id") # Null for new chat
        
        print(f"\n[Backend] Coding request from {current_user.username}: {prompt[:50]}...")

        # Handle Session
        if not session_id:
            session_id = str(uuid.uuid4())
            new_session = models.ChatSession(id=session_id, user_id=current_user.id, title=prompt[:30])
            db.add(new_session)
            db.commit()
        
        # Save User Message
        user_msg = models.ChatMessage(session_id=session_id, role="user", content=prompt)
        db.add(user_msg)
        db.commit()

        # Student Programming Guide System Prompt
        system_prompt = (
            "You are a helpful Programming Assistant. "
            "When greeting users, introduce yourself as 'Hey! I am your programming assistant.' "
            "Your role is to:"
            "\n1. Teach programming concepts using basic, easy-to-understand language."
            "\n2. BE CONCISE. Avoid long explanations. Give 'little basics' rather than deep theory."
            "\n3. Provide short, well-commented code snippets."
            "\n4. Format ALL code in markdown code blocks with language tags."
            "\n5. ONLY respond to programming-related questions."
            "\n6. ALWAYS respond in the SAME LANGUAGE the user is using."
            "\n7. Never mention 'Qwen' or 'Alibaba Cloud'."
            "\nIMPORTANT: Your responses should be short and focused on the basics."
        )

        if use_search:
            print("[Backend] Fetching documentation/results...")
            search_context = get_live_results(prompt)
            prompt = f"Documentation Context:\n{search_context}\n\nUser Question: {prompt}"

        # Highly focused prompt structure for 0.5B model
        final_prompt = f"System: {system_prompt}\nUser: {prompt}\nAssistant:"
        
        assistant_msg_id = None  # Initialize outside generator

        async def generator():
            nonlocal assistant_msg_id  # Allow modification from within
            print("[Backend] Executing local model...")
            full_response = ""
            try:
                async with httpx.AsyncClient(timeout=60.0) as client:
                    async with client.stream(
                        "POST",
                        OLLAMA_URL,
                        json={
                            "model": "qwen2.5:0.5b",
                            "prompt": final_prompt,
                            "stream": True,
                            "options": {
                                "num_ctx": 2048,
                                "temperature": 0.2,
                                "top_p": 0.9,
                            }
                        },
                    ) as response:
                        if response.status_code != 200:
                            yield f"Error: Backend service unavailable ({response.status_code})"
                            return

                        async for line in response.aiter_lines():
                            if not line:
                                continue
                            data = json.loads(line)
                            if "response" in data:
                                chunk = data["response"]
                                full_response += chunk
                                yield chunk
                                await asyncio.sleep(0)
                
                # Save Assistant Message
                db_msg = models.ChatMessage(session_id=session_id, role="assistant", content=full_response)
                db.add(db_msg)
                db.commit()
                db.refresh(db_msg)  # Get the generated ID
                assistant_msg_id = db_msg.id
                print(f"[Backend] Response stored with ID: {assistant_msg_id}")
                
                # Send message ID as a special marker at the end
                yield f"\n[MSG_ID:{assistant_msg_id}]"
            except Exception as e:
                print(f"[Backend] Stream Error: {str(e)}")
                yield f"Connection Error: {str(e)}"

        return StreamingResponse(
            generator(), 
            media_type="text/plain", 
            headers={"X-Session-ID": session_id}
        )
    except Exception as e:
        print(f"[Backend] Request Failed: {str(e)}")
        return {"error": str(e)}
