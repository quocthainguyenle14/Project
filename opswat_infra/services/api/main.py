from fastapi import FastAPI
import os

app = FastAPI(title="IEAP Core API")

@app.get("/")
def read_root():
    return {"message": "Welcome to IEAP Core API"}

@app.get("/health")
def health_check():
    # In a real scenario, this would check DB connection and Redis
    return {"status": "ok", "service": "api"}
