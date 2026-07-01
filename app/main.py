from fastapi import FastAPI
from app.api import jobs
from app.database import engine, Base

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Financial Transaction Processor")

app.include_router(jobs.router)

@app.get("/")
async def root():
    return {"message": "Financial Transaction Processor API", "version": "1.0.0"}

@app.get("/health")
async def health_check():
    return {"status": "healthy"}