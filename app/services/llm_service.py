# app/services/llm_service.py
import google.generativeai as genai
import json
import time
from typing import List, Dict
from app.config import settings

class LLMService:
    def __init__(self):
        if settings.GEMINI_API_KEY:
            genai.configure(api_key=settings.GEMINI_API_KEY)
            self.model = genai.GenerativeModel('gemini-1.5-flash')
        else:
            self.model = None
    
    def classify_transactions(self, transactions: List[Dict]) -> Dict:
        """Batch classify transactions"""
        if not self.model:
            return {}
        
        if not transactions:
            return {}
        
        # Prepare prompt for batch classification
        categories = ['Food', 'Shopping', 'Travel', 'Transport', 'Utilities', 
                     'Cash Withdrawal', 'Entertainment', 'Other']
        
        prompt = f"""Classify these transactions into exactly one of these categories: {', '.join(categories)}.
        Return ONLY a JSON object with transaction indices as keys and category as value.
        
        Transactions:
        {json.dumps(transactions, indent=2)}
        
        Example response: {{"0": "Food", "1": "Travel"}}
        """
        
        for attempt in range(3):
            try:
                response = self.model.generate_content(prompt)
                result = json.loads(response.text)
                return result
            except Exception as e:
                if attempt < 2:
                    time.sleep(2 ** attempt)  # Exponential backoff
                else:
                    print(f"LLM classification failed after 3 attempts: {e}")
                    return {}
        
        return {}
    
    def generate_summary(self, data: Dict) -> Dict:
        """Generate narrative summary"""
        if not self.model:
            return {
                'narrative': 'LLM not configured',
                'risk_level': 'low'
            }
        
        prompt = f"""Analyze this transaction data and return a JSON summary with:
        1. total_spend_by_currency: {{"INR": X, "USD": Y}}
        2. top_3_merchants: list of [merchant, amount] tuples
        3. anomaly_count: number
        4. narrative: 2-3 sentence spending summary
        5. risk_level: "low", "medium", or "high"
        
        Data:
        {json.dumps(data, indent=2)}
        """
        
        for attempt in range(3):
            try:
                response = self.model.generate_content(prompt)
                result = json.loads(response.text)
                return result
            except Exception as e:
                if attempt < 2:
                    time.sleep(2 ** attempt)
                else:
                    print(f"LLM summary failed after 3 attempts: {e}")
                    return {
                        'narrative': 'Failed to generate summary',
                        'risk_level': 'medium'
                    }
        
        return {
            'narrative': 'Failed to generate summary',
            'risk_level': 'medium'
        }