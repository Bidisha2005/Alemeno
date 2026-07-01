import pandas as pd

class AnomalyDetector:
    DOMESTIC_MERCHANTS = ['SWIGGY', 'OLA', 'IRCTC']
    
    @staticmethod
    def detect_statistical_outliers(df):
        anomalies = []
        
        for account, group in df.groupby('account_id'):
            median = group['amount'].median()
            threshold = median * 3
            
            for idx, row in group.iterrows():
                if row['amount'] > threshold:
                    anomalies.append({
                        'index': idx,
                        'reason': f"Amount {row['amount']:.2f} exceeds 3x account median ({threshold:.2f})"
                    })
        
        return anomalies
    
    @staticmethod
    def detect_domestic_usd_anomalies(df):
        anomalies = []
        
        for idx, row in df.iterrows():
            if row['currency'] == 'USD' and row['merchant'].upper() in AnomalyDetector.DOMESTIC_MERCHANTS:
                anomalies.append({
                    'index': idx,
                    'reason': f"USD transaction with domestic merchant {row['merchant']}"
                })
        
        return anomalies
    
    @staticmethod
    def detect_anomalies(df):
        all_anomalies = {}
        
        stat_anomalies = AnomalyDetector.detect_statistical_outliers(df)
        for a in stat_anomalies:
            all_anomalies[a['index']] = a['reason']
        
        domestic_anomalies = AnomalyDetector.detect_domestic_usd_anomalies(df)
        for a in domestic_anomalies:
            if a['index'] in all_anomalies:
                all_anomalies[a['index']] += f" | {a['reason']}"
            else:
                all_anomalies[a['index']] = a['reason']
        
        return all_anomalies