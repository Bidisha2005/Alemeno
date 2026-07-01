from sqlalchemy.orm import Session
from app.models import Job, Transaction, JobSummary
from uuid import UUID
from typing import Optional, List
from datetime import datetime

class JobCRUD:
    @staticmethod
    def create_job(db: Session, filename: str) -> Job:
        job = Job(filename=filename, status="pending")
        db.add(job)
        db.commit()
        db.refresh(job)
        return job
    
    @staticmethod
    def get_job(db: Session, job_id: UUID) -> Optional[Job]:
        return db.query(Job).filter(Job.id == job_id).first()
    
    @staticmethod
    def get_jobs(db: Session, status: Optional[str] = None) -> List[Job]:
        query = db.query(Job)
        if status:
            query = query.filter(Job.status == status)
        return query.order_by(Job.created_at.desc()).all()
    
    @staticmethod
    def update_job_status(db: Session, job_id: UUID, status: str, error_message: Optional[str] = None):
        job = JobCRUD.get_job(db, job_id)
        if job:
            job.status = status
            if status == "completed" or status == "failed":
                job.completed_at = datetime.utcnow()
            if error_message:
                job.error_message = error_message
            db.commit()
            db.refresh(job)
        return job
    
    @staticmethod
    def update_job_counts(db: Session, job_id: UUID, raw_count: int, clean_count: int):
        job = JobCRUD.get_job(db, job_id)
        if job:
            job.row_count_raw = raw_count
            job.row_count_clean = clean_count
            db.commit()
            db.refresh(job)
        return job

class TransactionCRUD:
    @staticmethod
    def create_transactions(db: Session, job_id: UUID, transactions_data: List[dict]) -> List[Transaction]:
        transactions = []
        for data in transactions_data:
            txn = Transaction(
                job_id=job_id,
                txn_id=data.get('txn_id'),
                date=data.get('date'),
                merchant=data.get('merchant'),
                amount=data.get('amount'),
                currency=data.get('currency'),
                status=data.get('status'),
                category=data.get('category', 'Uncategorised'),
                account_id=data.get('account_id'),
                is_anomaly=data.get('is_anomaly', False),
                anomaly_reason=data.get('anomaly_reason')
            )
            transactions.append(txn)
        
        db.add_all(transactions)
        db.commit()
        
        for txn in transactions:
            db.refresh(txn)
        
        return transactions
    
    @staticmethod
    def get_transactions(db: Session, job_id: UUID) -> List[Transaction]:
        return db.query(Transaction).filter(Transaction.job_id == job_id).all()
    
    @staticmethod
    def get_anomalies(db: Session, job_id: UUID) -> List[Transaction]:
        return db.query(Transaction).filter(
            Transaction.job_id == job_id,
            Transaction.is_anomaly == True
        ).all()
    
    @staticmethod
    def update_transaction_category(db: Session, transaction_id: UUID, category: str):
        txn = db.query(Transaction).filter(Transaction.id == transaction_id).first()
        if txn:
            txn.category = category
            db.commit()
            db.refresh(txn)
        return txn
    
    @staticmethod
    def update_transaction_llm_data(db: Session, transaction_id: UUID, llm_category: str, 
                                   llm_response: dict, llm_failed: bool = False):
        txn = db.query(Transaction).filter(Transaction.id == transaction_id).first()
        if txn:
            txn.llm_category = llm_category
            txn.llm_raw_response = llm_response
            txn.llm_failed = llm_failed
            if not llm_failed and llm_category:
                txn.category = llm_category
            db.commit()
            db.refresh(txn)
        return txn

class SummaryCRUD:
    @staticmethod
    def create_summary(db: Session, job_id: UUID, summary_data: dict) -> JobSummary:
        summary = JobSummary(
            job_id=job_id,
            total_spend_inr=summary_data.get('total_spend_inr', 0),
            total_spend_usd=summary_data.get('total_spend_usd', 0),
            top_merchants=summary_data.get('top_merchants', []),
            anomaly_count=summary_data.get('anomaly_count', 0),
            narrative=summary_data.get('narrative', ''),
            risk_level=summary_data.get('risk_level', 'low')
        )
        db.add(summary)
        db.commit()
        db.refresh(summary)
        return summary
    
    @staticmethod
    def get_summary(db: Session, job_id: UUID) -> Optional[JobSummary]:
        return db.query(JobSummary).filter(JobSummary.job_id == job_id).first()