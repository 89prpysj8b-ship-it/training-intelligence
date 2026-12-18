
from fastapi import FastAPI
from fastapi.responses import JSONResponse

app = FastAPI(
    title="Training Intelligence",
    version="0.1.0"
)

@app.get("/")
def home():
    return {
        "app": "Training Intelligence",
        "status": "online",
        "whoop": "not_connected"
    }

@app.get("/health")
def health():
    return JSONResponse({
        "status": "ok",
        "service": "training-intelligence"
    })
