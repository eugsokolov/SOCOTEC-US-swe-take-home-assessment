from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from database import engine, Base
from routers import documents, conversations

Base.metadata.create_all(bind=engine)

app = FastAPI(title="InspectorAI", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(documents.router)
app.include_router(conversations.router)


@app.get("/health")
def health():
    return {"status": "ok"}
