# Financial Transaction Processor

A production-ready backend system that processes financial transaction CSV files through a robust pipeline with data cleaning, anomaly detection, and automated classification. Built with FastAPI, PostgreSQL, Celery, Redis, and Docker.

## 📋 Table of Contents
- [Features](#-features)
- [Tech Stack](#-tech-stack)
- [Architecture](#-architecture)
- [Prerequisites](#-prerequisites)
- [Quick Start](#-quick-start)
- [API Endpoints with Commands](#-api-endpoints-with-commands)
- [Processing Pipeline](#-processing-pipeline)
- [CSV Format Requirements](#-csv-format-requirements)
- [Docker Commands](#-docker-commands)
- [Testing Commands](#-testing-commands)
- [Troubleshooting Commands](#-troubleshooting-commands)
- [Project Structure](#-project-structure)

## 🚀 Features

- **CSV Upload & Processing**: Upload transaction CSV files for automated processing
- **Data Cleaning**: Normalizes dates, currencies, statuses, and removes duplicates
- **Anomaly Detection**: Identifies statistical outliers and suspicious transactions
- **Async Processing**: Celery + Redis for reliable background job processing
- **RESTful API**: Full CRUD operations for jobs and results
- **Dockerized**: One-command deployment with Docker Compose
- **Scalable Architecture**: Ready for horizontal scaling with worker concurrency

## 🛠️ Tech Stack

| Component | Technology | Version |
|-----------|------------|---------|
| API Framework | FastAPI | 0.104.1 |
| Database | PostgreSQL | 15 |
| Job Queue | Celery | 5.3.4 |
| Message Broker | Redis | 7 |
| ORM | SQLAlchemy | 2.0.23 |
| Data Processing | Pandas | 2.1.3 |
| Containerization | Docker & Docker Compose | Latest |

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
git clone https://github.com/Bidisha2005/Alemeno.git
cd transaction-processor
