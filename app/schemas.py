from pydantic import BaseModel
from datetime import datetime
from uuid import UUID
from typing import Optional, List, Dict, Any

class JobCreate(BaseModel):
    filename: str

class JobResponse(BaseModel):
    id: UUID
    filename: str
    status: str
    row_count_raw: int
    row_count_clean: int
    created_at: datetime
    completed_at: Optional[datetime]
    error_message: Optional[str]

class JobStatusResponse(BaseModel):
    status: str
    summary: Optional[Dict[str, Any]] = None

class TransactionResponse(BaseModel):
    txn_id: Optional[str]
    date: datetime
    merchant: str
    amount: float
    currency: str
    status: str
    category: str
    account_id: str
    is_anomaly: bool
    anomaly_reason: Optional[str]
    llm_category: Optional[str]

class JobResultsResponse(BaseModel):
    transactions: List[TransactionResponse]
    anomalies: List[TransactionResponse]
    category_spend: Dict[str, float]
    narrative: str

class JobListResponse(BaseModel):
    id: UUID
    filename: str
    status: str
    row_count: int
    created_at: datetime