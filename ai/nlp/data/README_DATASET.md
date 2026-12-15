# CVKI NLP Dataset Specification

## Purpose

Dataset for training and evaluating the CVKI NLP complaint intelligence system.

## Supported Languages

- hi - Hindi
- hinglish - Romanized Hindi / Hinglish
- en - English
- mixed - Hindi-English code-mixed

## Complaint Categories

- open_damaged_manhole
- damaged_missing_road_sign
- road_waterlogging
- other_civic_issue

## Severity

- low
- medium
- high
- critical

## Risk

- none
- property_damage
- traffic_disruption
- public_safety
- life_safety

## Entities

- location
- road
- landmark

## Record Schema

Each JSONL record contains: id, text, language, category, severity, risk, entities.

## Dataset Target

Initial target: 3,000-5,000 high-quality labeled complaints.

## Dataset Split

- Training: 80%
- Validation: 10%
- Test: 10%

## Important

The pretrained MuRIL model works without this dataset. This dataset is required for CVKI-specific MuRIL fine-tuning.
