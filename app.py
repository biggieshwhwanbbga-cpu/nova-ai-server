
import os
import requests
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

app = FastAPI(title="NOVA AI Server")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

class ChatRequest(BaseModel):
    message: str

@app.get("/")
def home():
    return {
        "name": "NOVA AI",
        "status": "online"
    }

@app.post("/chat")
def chat(data: ChatRequest):
    api_key = os.getenv("OPENROUTER_API_KEY")

    if not api_key:
        raise HTTPException(
            status_code=500,
            detail="AI API key is not configured"
        )

    try:
        response = requests.post(
            "https://openrouter.ai/api/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json"
            },
            json={
                "model": os.getenv(
                    "OPENROUTER_MODEL",
                    "openrouter/free"
                ),
                "messages": [
                    {
                        "role": "system",
                        "content": (
                            "أنت NOVA AI، مساعد ذكي "
                            "تجيب باللغة العربية بوضوح "
                            "وتساعد المستخدم بأدب."
                        )
                    },
                    {
                        "role": "user",
                        "content": data.message
                    }
                ]
            },
            timeout=90
        )

        response.raise_for_status()
        result = response.json()
        answer = result["choices"][0]["message"]["content"]

        return {"reply": answer}

    except requests.RequestException:
        raise HTTPException(
            status_code=502,
            detail="AI provider connection failed"
        )
    except (KeyError, IndexError, TypeError):
        raise HTTPException(
            status_code=502,
            detail="Invalid AI provider response"
        )
      
