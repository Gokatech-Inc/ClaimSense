# ClaimSense — AI-Powered Insurance Claims Intelligence Platform

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.12-3776AB?style=flat-square&logo=python&logoColor=white" />
  <img src="https://img.shields.io/badge/FastAPI-0.115-009688?style=flat-square&logo=fastapi&logoColor=white" />
  <img src="https://img.shields.io/badge/Claude_AI-Anthropic-8B5CF6?style=flat-square" />
  <img src="https://img.shields.io/badge/PyTorch-2.2-EE4C2C?style=flat-square&logo=pytorch&logoColor=white" />
  <img src="https://img.shields.io/badge/PostgreSQL-15-336791?style=flat-square&logo=postgresql&logoColor=white" />
  <img src="https://img.shields.io/badge/Docker-Ready-2496ED?style=flat-square&logo=docker&logoColor=white" />
  <img src="https://img.shields.io/badge/License-MIT-22C55E?style=flat-square" />
</p>

> **Enterprise Insurance Claims Intelligence Platform** — AI-powered claims intake, multi-signal fraud detection using gradient boosting + neural network ensemble, automated risk scoring, settlement recommendation generation, and SLA tracking — built for P&C, health, and auto insurers.

---

## Overview

ClaimSense transforms insurance claims processing from a manual, inconsistency-prone workflow into an AI-driven pipeline. Claims are ingested via API, automatically triaged by type and severity, scored for fraud risk using a two-model ensemble (gradient boosting on structured signals + PyTorch anomaly detector), and routed to the appropriate adjuster queue. Claude AI generates settlement recommendations and decision narratives for complex claims. SLA timers track adjuster response and resolution deadlines.

Designed for **P&C insurers, health plans, auto insurance carriers, and TPAs** processing high volumes of claims that require speed, accuracy, and explainability.

---

## Architecture

```
┌──────────────────────────────────────────────────────────────────┐
│                     ClaimSense Platform                          │
│                                                                  │
│  ┌──────────┐  ┌──────────────┐  ┌────────────┐  ┌──────────┐  │
│  │  Claims  │  │    Fraud     │  │ Settlement │  │  Auth    │  │
│  │   API    │  │ Detection API│  │    API     │  │  API     │  │
│  └────┬─────┘  └──────┬───────┘  └─────┬──────┘  └──────────┘  │
│       │               │                │                        │
│  ┌────▼───────────────▼────────────────▼──────────────────┐     │
│  │                  Service Layer                          │     │
│  │  ┌───────────────────────┐  ┌────────────────────────┐ │     │
│  │  │  Fraud Detection      │  │  Settlement Engine     │ │     │
│  │  │  GradientBoosting +   │  │  Claude AI Narrative   │ │     │
│  │  │  PyTorch Anomaly Net  │  │  Rule-Based Baseline   │ │     │
│  │  └───────────────────────┘  └────────────────────────┘ │     │
│  └─────────────────────────────────────────────────────────┘     │
│                         │                                        │
│  ┌──────────────────────▼──────────────────────────────────┐    │
│  │             PostgreSQL 15  ·  Redis 7 Cache              │    │
│  │        claims · fraud_scores · settlements · audit       │    │
│  └─────────────────────────────────────────────────────────┘    │
└──────────────────────────────────────────────────────────────────┘
```

---

## Features

### 1. Claims Intake & Triage
Accept claims across types: AUTO, HEALTH, PROPERTY, LIABILITY, WORKERS_COMP. Auto-classify severity (LOW, MEDIUM, HIGH, CATASTROPHIC) based on claimed amount, injury indicators, and claim history. Route to appropriate adjuster queue by type and severity.

### 2. Fraud Detection Engine
Two-model ensemble for fraud risk scoring (0–100):
- **Gradient Boosting** (scikit-learn): Structured signals — claim frequency, amount vs. policy limit ratio, time-to-report lag, prior fraud history, geographic anomalies
- **PyTorch Anomaly Detector**: Deep autoencoder trained on clean claims; high reconstruction error flags statistical anomalies

Fraud tiers: CLEAN (0–24) · REVIEW (25–49) · SUSPICIOUS (50–74) · HIGH_RISK (75–100)

### 3. AI Settlement Recommendations
Claude AI analyzes claim details, policy coverage, comparable settlements, and jurisdiction rules to generate settlement range recommendations with rationale. Adjusters receive structured recommendations with supporting citations.

### 4. SLA Tracking & Escalation
Configurable SLA timelines per claim type and severity. Automatic escalation alerts when SLA deadlines approach. Compliance dashboard shows percentage of claims meeting state-mandated response windows.

### 5. Audit Trail & Compliance
Every claim action — intake, triage, fraud score, adjuster note, status change, settlement offer — is timestamped and attributed to a user for full regulatory audit trail.

---

## API Endpoints

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| POST | `/api/v1/auth/register` | Public | Register user |
| POST | `/api/v1/auth/login` | Public | Login, receive JWT |
| POST | `/api/v1/claims` | Required | Submit new claim |
| GET | `/api/v1/claims` | Required | List claims with filters |
| GET | `/api/v1/claims/{id}` | Required | Get claim detail |
| PUT | `/api/v1/claims/{id}/status` | Adjuster/Admin | Update claim status |
| POST | `/api/v1/fraud/score/{claim_id}` | Required | Run fraud detection |
| GET | `/api/v1/fraud/score/{claim_id}` | Required | Get fraud score |
| POST | `/api/v1/settlements/{claim_id}` | Required | Generate settlement recommendation |
| GET | `/api/v1/claims/sla-alerts` | Required | Get SLA breach alerts |
| GET | `/health` | Public | Health check |

---

## Getting Started

```bash
git clone https://github.com/Gokatech-Inc/ClaimSense.git
cd ClaimSense && cp .env.example .env
docker-compose up -d
# API: http://localhost:8000 · Docs: http://localhost:8000/docs
```

### Local Development
```bash
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
docker-compose up -d db
uvicorn app.main:app --reload
```

---

## License

MIT License — **Gokatech Inc** · Insurance Technology
