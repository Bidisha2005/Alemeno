
### Request Lifecycle

1. **Upload**: Client POSTs CSV → FastAPI validates → creates Job record → enqueues to Celery → returns job_id
2. **Processing**: Worker picks job → data cleaning → anomaly detection → stores results
3. **Status Polling**: Client GETs status → FastAPI queries DB → returns current state
4. **Results Retrieval**: Client GETs results → FastAPI returns structured data

## 📋 Prerequisites

- **Docker** (version 20.10+)
- **Docker Compose** (version 2.0+)
- **Git** (optional, for cloning)
- **Curl** (for API testing)

## 🚦 Quick Start

### 1. Clone the Repository

```bash
git clone <your-repo-url>
cd transaction-processor