from fastapi import APIRouter, UploadFile, File, HTTPException, Depends, Query
from sqlalchemy.orm import Session
from app.database import get_db
from app.crud import JobCRUD, TransactionCRUD, SummaryCRUD
from app.tasks import process_csv
from uuid import UUID
from typing import Optional
import pandas as pd
from io import StringIO

router = APIRouter(prefix="/jobs", tags=["jobs"])

@router.post("/upload")
async def upload_csv(file: UploadFile = File(...), db: Session = Depends(get_db)):
    if not file.filename.endswith('.csv'):
        raise HTTPException(status_code=400, detail="Only CSV files are allowed")
    
    content = await file.read()
    csv_content = content.decode('utf-8')
    
    try:
        df = pd.read_csv(StringIO(csv_content))
        required_columns = ['txn_id', 'date', 'merchant', 'amount', 'currency', 
                          'status', 'category', 'account_id', 'notes']
        missing_cols = [col for col in required_columns if col not in df.columns]
        if missing_cols:
            raise HTTPException(status_code=400, detail=f"Missing columns: {missing_cols}")
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Invalid CSV: {str(e)}")
    
    job = JobCRUD.create_job(db, file.filename)
    process_csv.delay(str(job.id), csv_content)
    
    return {"job_id": job.id, "message": "Job created and queued"}

@router.get("/{job_id}/status")
async def get_job_status(job_id: UUID, db: Session = Depends(get_db)):
    job = JobCRUD.get_job(db, job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    
    response = {"status": job.status}
    
    if job.status == "completed":
        summary = SummaryCRUD.get_summary(db, job_id)
        if summary:
            response["summary"] = {
                "total_transactions": job.row_count_clean,
                "anomaly_count": summary.anomaly_count,
                "total_spend_inr": summary.total_spend_inr,
                "total_spend_usd": summary.total_spend_usd,
                "risk_level": summary.risk_level
            }
    
    if job.status == "failed":
        response["error_message"] = job.error_message
    
    return response

@router.get("/{job_id}/results")
async def get_job_results(job_id: UUID, db: Session = Depends(get_db)):
    job = JobCRUD.get_job(db, job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    
    if job.status != "completed":
        raise HTTPException(status_code=400, detail="Job not completed yet")
    
    transactions = TransactionCRUD.get_transactions(db, job_id)
    anomalies = TransactionCRUD.get_anomalies(db, job_id)
    summary = SummaryCRUD.get_summary(db, job_id)
    
    category_spend = {}
    for t in transactions:
        category = t.llm_category or t.category
        category_spend[category] = category_spend.get(category, 0) + t.amount
    
    return {
        "transactions": [
            {
                "txn_id": t.txn_id,
                "date": t.date.isoformat() if t.date else None,
                "merchant": t.merchant,
                "amount": t.amount,
                "currency": t.currency,
                "status": t.status,
                "category": t.llm_category or t.category,
                "account_id": t.account_id,
                "is_anomaly": t.is_anomaly,
                "anomaly_reason": t.anomaly_reason
            }
            for t in transactions
        ],
        "anomalies": [
            {
                "txn_id": t.txn_id,
                "date": t.date.isoformat() if t.date else None,
                "merchant": t.merchant,
                "amount": t.amount,
                "currency": t.currency,
                "status": t.status,
                "category": t.llm_category or t.category,
                "account_id": t.account_id,
                "anomaly_reason": t.anomaly_reason
            }
            for t in anomalies
        ],
        "category_spend": category_spend,
        "narrative": summary.narrative if summary else ""
    }

@router.get("/")
async def list_jobs(
    status: Optional[str] = Query(None, regex="^(pending|processing|completed|failed)$"),
    db: Session = Depends(get_db)
):
    jobs = JobCRUD.get_jobs(db, status)
    
    return [
        {
            "id": job.id,
            "filename": job.filename,
            "status": job.status,
            "row_count": job.row_count_clean or job.row_count_raw,
            "created_at": job.created_at.isoformat()
        }
        for job in jobs
    ]