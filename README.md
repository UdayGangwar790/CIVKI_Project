# CVKI — Civic Visual Knowledge Intelligence

**AI-Powered Civic Issue Detection and Smart City Governance**

**Version:** 1.0.0 (Release Baseline M12)  
**Objective:** Evidence-Aware Civic Decision Support & Operational Action Intelligence

## Project Overview

Civic Visual Knowledge Intelligence (CVKI) is an explainable civic decision-support platform that integrates Artificial Intelligence, Computer Vision, Geospatial Intelligence, and Natural Language Processing.

It transforms citizen-reported civic problems, including images, GPS coordinates, and vernacular descriptions, into structured, location-aware, and evidence-supported cases.

The platform supports automated hazard detection, authority resolution, operational recommendations, field inspection verification, cryptographic provenance, and civic knowledge graph projections.

> **Important:** CVKI is a decision-support system, not an autonomous governance platform. All operational recommendations require human review. It does not autonomously dispatch municipal work crews, authorize public expenditure, or declare physical resolution.

## Key Features

- AI-based civic issue detection using YOLOv8.
- GPS-based location identification and geospatial intelligence.
- Road-level authority and jurisdiction mapping.
- NLP-based citizen complaint understanding.
- Multimodal consistency analysis between visual and textual evidence.
- Evidence-aware decision support and operational triage.
- Deterministic remediation playbooks.
- Geofenced field inspection protocols.
- Government portal integration support.
- SHA-256 evidence provenance and audit records.
- Civic knowledge graph projections.

## Complete End-to-End Workflow

The platform operates through a 15-stage audited civic intelligence lifecycle:

1. Citizen Report
2. Computer Vision Detection
3. Reverse Geocoding and Road Context
4. Evidence-Backed Authority Resolution
5. Case Persistence and Case Reference
6. Multimodal and Vernacular Normalization
7. Cross-Modal Consistency Analysis
8. Active Clarification
9. Decision Support and Operational Triage
10. Action Playbook Matching
11. Field Inspection Protocol Generation
12. Field Inspection Execution and Audit
13. Authority Review Portal
14. Government Portal Integration
15. Provenance Ledger and Civic Knowledge Graph

## Technical Architecture

| Module | Subsystem | Implementation |
|---|---|---|
| M1 / M8 | Computer Vision | Ultralytics YOLOv8n frozen baseline |
| M2 / M5 / M6 | Geospatial Intelligence | Road normalization, spatial recurrence, authority verification |
| M3 / M4 | Persistence and RBAC | MongoDB, JWT, role enforcement |
| M7 | Government Integration | Pluggable portal adapters |
| M9 | Multimodal Intelligence | Vernacular normalization and consistency evaluation |
| M10 | Decision Support | Action playbooks and field inspection |
| M11 | Production Readiness | Prometheus, logging, health checks |
| M12 | Validation and Freeze | End-to-end verification and security audits |

## Computer Vision Model

The frozen production computer vision baseline is **YOLOv8n M1.13**.

- **Checkpoint:** `ai/computer_vision/computer_vision/training/runs/yolov8n_m1_13/weights/best.pt`
- **SHA-256:** `602160d4851e0d79c34cb23b828bde474fc4c164eaf1a1c2a884cfb372f4bda3`
- **Dataset:** `ai/computer_vision/computer_vision/dataset_m1_13`
- **Supported classes:** 3

Classes:
0. `open_damaged_manhole`
1. `damaged_missing_road_sign`
2. `road_waterlogging`

Citizens can also file manual reports for garbage overflow or illegal dumping, and for open or blocked drains. AI detection for those two categories is pending independent validation.

## Epistemic Safety and Decision Boundaries

CVKI enforces the following distinctions:

- Model observation is not verified evidence.
- User-reported information is not verified evidence.
- System-derived information is not physical ground truth.
- CV confidence is not civic severity.
- Government portal status marked RESOLVED does not automatically establish physical resolution in CVKI.

All recommendations require human review. Physical resolution requires formal field inspection or authorized officer sign-off.

## Security and Privacy

- Secrets and connection strings are loaded through environment variables.
- Administrative routes enforce role-based authorization.
- Outbound requests use approved-domain restrictions.
- Private IP and cloud metadata addresses are blocked.
- Request payloads are bounded.
- Public map views use coordinate jitter to protect citizen privacy.
- Personally identifiable information is excluded from public knowledge graph projections.

## Technology Stack

- **Frontend:** React, Vite
- **Backend:** Python, FastAPI
- **Computer Vision:** YOLOv8, OpenCV
- **NLP:** MuRIL and rule-based vernacular normalization
- **Geospatial:** GPS, OpenStreetMap, Nominatim, GeoJSON
- **Database:** MongoDB
- **Authentication:** JWT and role-based access control

## Quick Start

### Prerequisites

- Python 3.14
- Node.js 24
- MongoDB 6.0+

### Backend Setup

```bash
python -m venv .venv

# Windows
.venv\Scripts\activate

pip install -r backend/requirements.txt

uvicorn app.main:app --app-dir backend --host 127.0.0.1 --port 8000 --reload
```

### Frontend Setup

```bash
cd frontend
npm ci
npm run dev
```

### Verification

```bash
pytest backend/tests/test_m12_product_e2e.py -v

pytest backend/tests/test_m108_security_hardening.py backend/tests/test_m108_epistemic_safety.py -v

python backend/tests/benchmark_m12_final.py
```

## Known Limitations

- The frozen vision checkpoint supports three classes.
- No 3D depth estimation or volumetric pothole measurement.
- Daytime bias in the dataset.
- Rule-based NLP may not handle all contextual slang and dialect variations.
- Government portal APIs may be unconfigured or unavailable.
- The free paper pilot runs the three-class M1.13 detector with ONNX Runtime. Garbage overflow and open or blocked drains support manual reporting. MuRIL inference is available in the full local setup.

For details, see `docs/m12_known_limitations.md`.

## Documentation Index

- Complete System Audit (M12.1): `docs/m12_1_system_audit.md`
- Research Reproducibility: `docs/m12_reproducibility.md`
- Security and Privacy Audit: `docs/m12_security_audit.md`
- Epistemic Safety Audit: `docs/m12_epistemic_safety_audit.md`
- Final System Architecture: `docs/m12_final_architecture.md`
- API Reference: `docs/m12_api_reference.md`
- Deployment Guide: `docs/m12_deployment.md`
- Civic pilot deployment: `docs/civic-pilot-deployment.md`
- [Civic pilot acceptance and live links](docs/civic-pilot-acceptance.md)
- [Pilot verification results](docs/civic-pilot-verification.md)
- [Garbage and drain vision data review](docs/civic-vision-data-review.md)
- User Guide: `docs/m12_user_guide.md`
- Developer Guide: `docs/m12_developer_guide.md`
- Known Limitations: `docs/m12_known_limitations.md`
- Final Research and Product Evaluation: `docs/m12_final_evaluation.md`
- CVKI Final Freeze and Sign-Off: `docs/m12_final_signoff.md`

## Vision

To contribute towards smarter, safer, and more accountable cities through AI-driven civic intelligence and evidence-based urban governance.

---

**CVKI — Civic Visual Knowledge Intelligence**  
*Evidence-aware AI for smarter civic infrastructure management.*
