# main.py
from fastapi import FastAPI

from app.routers import Intent, Frictionless,predict

app = FastAPI(title="Amazon Pulse")

app.include_router(Intent.router)
app.include_router(Frictionless.router)
app.include_router(predict.router)


@app.get("/")
async def root():
    return {
        "service": "Amazon Pulse",
        "modules": ["intent-engine", "frictionless-checkout", "stockout-predictor"],
        "docs": "/docs",
    }