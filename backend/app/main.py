from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.routes import chat, interactions

app = FastAPI(
    title=settings.APP_NAME,
    description="AI-First CRM HCP Module - Log Interaction Screen backend, powered by LangGraph + Groq",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],   # tighten this to your frontend URL in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routers
app.include_router(interactions.router)
app.include_router(interactions.hcp_router)
app.include_router(chat.router)


@app.get("/")
def root():
    return {
        "status": "Backend is running",
        "service": settings.APP_NAME,
        "docs": "/docs",
        "ai_model": settings.GROQ_MODEL,
    }


@app.on_event("startup")
def startup_validation():
    settings.validate()
    print(f"✅ {settings.APP_NAME} started successfully")
    print(f"✅ Using Groq model: {settings.GROQ_MODEL}")