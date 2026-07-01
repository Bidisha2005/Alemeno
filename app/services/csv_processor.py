import pandas as pd
from datetime import datetime
import re
from io import StringIO

class CSVProcessor:
    @staticmethod
    def parse_date(date_str):
        if pd.isna(date_str):
            return None
        
        date_str = str(date_str).strip()
        
        try:
            return datetime.strptime(date_str, "%d-%m-%Y")
        except ValueError:
            pass
        
        try:
            return datetime.strptime(date_str, "%Y/%m/%d")
        except ValueError:
            pass
        
        return None
    
    @staticmethod
    def clean_amount(amount_str):
        if pd.isna(amount_str):
            return None
        
        amount_str = str(amount_str).strip()
        cleaned = re.sub(r'[^\d.]', '', amount_str)
        
        try:
            return float(cleaned)
        except ValueError:
            return None
    
    @staticmethod
    def process_csv(file_content):
        df = pd.read_csv(StringIO(file_content))
        
        df['date'] = df['date'].apply(CSVProcessor.parse_date)
        df['amount'] = df['amount'].apply(CSVProcessor.clean_amount)
        df['currency'] = df['currency'].str.upper()
        df['status'] = df['status'].str.upper()
        df['category'] = df['category'].fillna('Uncategorised')
        
        df = df.drop_duplicates()
        
        return df