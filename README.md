# CVKI – Civic Visual Knowledge Intelligence

### AI-Powered Civic Issue Detection and Smart City Governance

CVKI (Civic Visual Knowledge Intelligence) is an intelligent civic technology platform designed to improve urban infrastructure monitoring and public issue management through Artificial Intelligence, Computer Vision, Geospatial Intelligence, and Natural Language Processing.

The platform aims to transform citizen-reported civic problems into structured, location-aware, and evidence-supported cases that can be mapped to relevant authorities for better monitoring and accountability.

## Key Features

- **AI-Based Civic Issue Detection:** Uses YOLOv8-based computer vision to identify visible civic infrastructure problems.
- **Geospatial Intelligence:** Uses GPS coordinates, geocoding, and road-network information to identify the reported location.
- **Road-Level Authority Mapping:** Connects identified road segments with relevant responsible departments using structured jurisdiction datasets.
- **NLP-Based Complaint Understanding:** Processes citizen complaint descriptions to extract useful contextual information.
- **Evidence-Based Complaint Management:** Combines image, text, and geographical evidence to support complaint assessment.
- **Resolution Verification:** Aims to distinguish administrative complaint status from independently verifiable physical resolution.
- **Smart Governance:** Supports transparent civic issue tracking and data-driven urban infrastructure management.

## Computer Vision Module

The current baseline uses YOLOv8n with three civic issue classes:

1. Open / Damaged Manhole
2. Damaged / Missing Road Sign
3. Road Waterlogging

The model identifies visible issues through object detection and generates bounding boxes, class predictions, and confidence scores.

## Technology Stack

- **Frontend:** React, Vite
- **Backend:** Python, FastAPI
- **Computer Vision:** YOLOv8, OpenCV
- **Natural Language Processing:** MuRIL
- **Geospatial Intelligence:** GPS, OpenStreetMap, Nominatim, GeoJSON
- **Database / Infrastructure:** MongoDB and supporting geospatial data services

## Research Direction

CVKI explores the integration of computer vision, geospatial intelligence, multimodal evidence analysis, and authority mapping into a unified civic intelligence framework.

Its broader research objective is to develop a reliable, evidence-aware system for civic issue identification, responsible authority mapping, and verifiable resolution monitoring.

## Vision

To contribute towards smarter, safer, and more accountable cities through AI-driven civic intelligence and evidence-based urban governance.
