from fastapi import FastAPI

app = FastAPI(
    title="AI Booking Assistant",
    description="LangGraph-powered travel booking assistant",
    version="0.1.0",
)


@app.get("/")
def root():
    return {
        "message": "AI Booking Assistant API",
        "version": "0.1.0",
    }


@app.get("/health")
def health():
    return {
        "status": "healthy",
        "service": "ai-booking-assistant",
    }