from celery import Celery
from app.config import settings
from app.database import SessionLocal
from app.crud import JobCRUD, TransactionCRUD, SummaryCRUD
from app.services.csv_processor import CSVProcessor
from app.services.anomaly_detector import AnomalyDetector
import pandas as pd
from uuid import UUID

celery_app = Celery('tasks', broker=settings.REDIS_URL)
celery_app.conf.update(
    task_serializer='json',
    accept_content=['json'],
    result_serializer='json',
    timezone='UTC',
    enable_utc=True,
)

@celery_app.task(bind=True, max_retries=3)
def process_csv(self, job_id: str, csv_content: str):
    db = SessionLocal()
    
    try:
        JobCRUD.update_job_status(db, UUID(job_id), "processing")
        
        # Clean data
        df = CSVProcessor.process_csv(csv_content)
        raw_count = len(df)
        df_clean = df.dropna(subset=['amount', 'date'])
        clean_count = len(df_clean)
        JobCRUD.update_job_counts(db, UUID(job_id), raw_count, clean_count)
        
        # Detect anomalies
        anomalies = AnomalyDetector.detect_anomalies(df_clean)
        
        # Create transactions
        transactions_data = []
        for idx, row in df_clean.iterrows():
            txn_data = {
                'txn_id': row.get('txn_id'),
                'date': row['date'],
                'merchant': row['merchant'],
                'amount': row['amount'],
                'currency': row['currency'],
                'status': row['status'],
                'category': row.get('category', 'Uncategorised'),
                'account_id': row['account_id'],
                'is_anomaly': idx in anomalies,
                'anomaly_reason': anomalies.get(idx)
            }
            transactions_data.append(txn_data)
        
        transactions = TransactionCRUD.create_transactions(db, UUID(job_id), transactions_data)
        
        # Calculate summary
        all_transactions = TransactionCRUD.get_transactions(db, UUID(job_id))
        
        spend_by_currency = {'INR': 0, 'USD': 0}
        merchant_spend = {}
        anomaly_count = sum(1 for t in all_transactions if t.is_anomaly)
        
        for t in all_transactions:
            currency = t.currency.upper()
            if currency in spend_by_currency:
                spend_by_currency[currency] += t.amount
            
            if t.merchant in merchant_spend:
                merchant_spend[t.merchant] += t.amount
            else:
                merchant_spend[t.merchant] = t.amount
        
        top_merchants = sorted(merchant_spend.items(), key=lambda x: x[1], reverse=True)[:3]
        
        # Create summary
        summary_dict = {
            'total_spend_inr': spend_by_currency.get('INR', 0),
            'total_spend_usd': spend_by_currency.get('USD', 0),
            'top_merchants': top_merchants,
            'anomaly_count': anomaly_count,
            'narrative': f"Total spend: INR {spend_by_currency.get('INR', 0):.2f}, USD {spend_by_currency.get('USD', 0):.2f}. Top merchants: {', '.join([m[0] for m in top_merchants])}. Found {anomaly_count} anomalies.",
            'risk_level': 'high' if anomaly_count > 10 else 'medium' if anomaly_count > 5 else 'low'
        }
        SummaryCRUD.create_summary(db, UUID(job_id), summary_dict)
        
        JobCRUD.update_job_status(db, UUID(job_id), "completed")
        
    except Exception as e:
        JobCRUD.update_job_status(db, UUID(job_id), "failed", str(e))
        raise
    finally:
        db.close()