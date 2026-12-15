# CVKI NLP Dataset

This dataset is used for training and evaluating the CVKI NLP module.

## Supported Languages

- Hindi
- Hinglish
- English
- Mixed Hindi-English civic complaints

## Complaint Categories

The initial CVKI categories are:

1. `open_damaged_manhole`
2. `damaged_missing_road_sign`
3. `road_waterlogging`
4. `other_civic_issue`

## Annotation Fields

Each complaint record should contain:

- `id`
- `text`
- `language`
- `category`
- `severity`
- `risk`
- `entities`

## Example

```json
{
  "id": "complaint_0001",
  "text": "Sadak par bahut pani bhar gaya hai aur logon ko chalne mein dikkat ho rahi hai.",
  "language": "hi",
  "category": "road_waterlogging",
  "severity": "high",
  "risk": "public_safety",
  "entities": {
    "location": [],
    "road": [],
    "landmark": []
  }
}