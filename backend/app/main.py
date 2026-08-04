import logging

from fastapi import FastAPI

from app.routers import auth, reports

logging.basicConfig(level=logging.INFO)

app = FastAPI(title="CivicEye API")

app.include_router(auth.router)
app.include_router(reports.router)


@app.get("/health")
def health():
    return {"status": "ok"}
