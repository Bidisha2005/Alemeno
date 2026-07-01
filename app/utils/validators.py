import pandas as pd
from fastapi import HTTPException

class CSVValidator:
    REQUIRED_COLUMNS = ['txn_id', 'date', 'merchant', 'amount', 'currency', 
                       'status', 'category', 'account_id', 'notes']
    
    @staticmethod
    def validate_structure(df: pd.DataFrame) -> None:
        missing_cols = [col for col in CSVValidator.REQUIRED_COLUMNS if col not in df.columns]
        if missing_cols:
            raise HTTPException(
                status_code=400,
                detail=f"Missing required columns: {missing_cols}"
            )