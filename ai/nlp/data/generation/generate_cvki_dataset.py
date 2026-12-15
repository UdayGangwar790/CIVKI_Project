import json
from pathlib import Path
from itertools import product


OUTPUT_PATH = (
    Path(__file__).resolve().parent.parent
    / "dataset_cvki_master.jsonl"
)

TARGET_PER_CATEGORY = 1000


CATEGORIES = [
    "open_damaged_manhole",
    "damaged_missing_road_sign",
    "road_waterlogging",
    "other_civic_issue",
]


LANGUAGES = ["hi", "hinglish", "en", "mixed"]


CONTEXTS = [
    ("Muradnagar", "GT Road", "Muradnagar Railway Station"),
    ("Ghaziabad", "NH-58", "Ghaziabad Railway Station"),
    ("Modinagar", "Delhi-Meerut Road", "Modinagar Railway Station"),
    ("Meerut", "Meerut Bypass", "Meerut Cantt Railway Station"),
    ("Bareilly", "Lucknow-Bareilly Road", "Bareilly Junction"),
    ("Delhi", "Outer Ring Road", "Kashmere Gate"),
    ("Noida", "Dadri Road", "Noida Sector 18"),
    ("Gurugram", "MG Road", "IFFCO Chowk"),
    ("Lucknow", "Shaheed Path", "Lucknow Airport"),
    ("Kanpur", "GT Road", "Kanpur Central"),
]


MANHOLE = {
    "hi": [
        "सड़क पर खुला मैनहोल है और लोगों के गिरने का खतरा है।",
        "मैनहोल का ढक्कन गायब है और राहगीरों के लिए खतरा बना हुआ है।",
        "खुला मैनहोल रात में दिखाई नहीं देता और दुर्घटना हो सकती है।",
        "मैनहोल क्षतिग्रस्त होकर सड़क के बीच में खुला पड़ा है।",
        "सड़क किनारे खुला मैनहोल बच्चों और पैदल यात्रियों के लिए जोखिम है।",
    ],
    "hinglish": [
        "road par manhole khula hua hai aur log gir sakte hain.",
        "manhole ka cover missing hai aur pedestrians ke liye dangerous hai.",
        "raat mein open manhole clearly visible nahi hai aur accident ho sakta hai.",
        "manhole damaged hai aur road par open pada hua hai.",
        "roadside open manhole ki wajah se public safety risk hai.",
    ],
    "en": [
        "There is an open manhole on the road and people may fall.",
        "The manhole cover is missing and creates a danger for pedestrians.",
        "The open manhole is difficult to see at night and could cause an accident.",
        "A damaged manhole is left open in the middle of the road.",
        "An open roadside manhole is creating a safety risk for pedestrians.",
    ],
    "mixed": [
        "Road par manhole open hai aur pedestrians ke liye dangerous hai.",
        "Manhole ka cover missing hai, isliye public ke liye risk hai.",
        "Raat mein open manhole visible nahi hai aur accident ho sakta hai.",
        "Damaged manhole road par open pada hai aur traffic affected hai.",
        "Roadside open manhole ki wajah se public safety concern hai.",
    ],
}


SIGN = {
    "hi": [
        "सड़क का ट्रैफिक साइन टूट गया है और वाहन चालकों को परेशानी हो रही है।",
        "दिशा बताने वाला रोड साइन क्षतिग्रस्त है और सही जानकारी नहीं दे रहा है।",
        "महत्वपूर्ण ट्रैफिक साइन गायब है जिससे वाहन चालकों को भ्रम हो रहा है।",
        "सड़क का चेतावनी संकेत टूटकर गिर गया है और इसकी जगह खाली है।",
        "खराब रोड साइन के कारण रात में रास्ता समझना मुश्किल हो रहा है।",
    ],
    "hinglish": [
        "road ka traffic sign toot gaya hai aur drivers ko dikkat ho rahi hai.",
        "direction wala road sign damaged hai aur proper information nahi de raha.",
        "important traffic sign missing hai aur drivers confuse ho rahe hain.",
        "warning sign toot kar gir gaya hai aur uski jagah empty hai.",
        "damaged road sign ki wajah se raat mein route samajhna difficult hai.",
    ],
    "en": [
        "The traffic sign on the road is damaged and confusing drivers.",
        "The directional road sign is damaged and does not provide proper information.",
        "An important traffic sign is missing and drivers are getting confused.",
        "The warning sign has broken and the sign position is now empty.",
        "The damaged road sign makes the route difficult to understand at night.",
    ],
    "mixed": [
        "Traffic sign damaged hai aur drivers ko direction samajhne mein problem ho rahi hai.",
        "Road ka direction sign broken hai aur proper information nahi mil rahi.",
        "Important traffic sign missing hai aur drivers confuse ho rahe hain.",
        "Warning sign toot gaya hai aur location par sign available nahi hai.",
        "Damaged road sign ki wajah se night driving unsafe lag rahi hai.",
    ],
}


WATERLOGGING = {
    "hi": [
        "बारिश के बाद सड़क पर पानी भर गया है और यातायात प्रभावित है।",
        "सड़क पर भारी जलभराव के कारण वाहन धीरे चल रहे हैं।",
        "इलाके की मुख्य सड़क पानी में डूबी हुई है और लोगों को परेशानी हो रही है।",
        "बारिश का पानी सड़क पर जमा है और पैदल चलना मुश्किल है।",
        "जलभराव के कारण सड़क पर लंबा ट्रैफिक जाम लग रहा है।",
    ],
    "hinglish": [
        "baarish ke baad road par paani bhar gaya hai aur traffic slow hai.",
        "road par heavy waterlogging hai aur vehicles slowly move kar rahe hain.",
        "main road paani mein doobi hui hai aur public ko problem ho rahi hai.",
        "rain water road par jama hai aur walking difficult ho gayi hai.",
        "waterlogging ki wajah se road par long traffic jam lag raha hai.",
    ],
    "en": [
        "Waterlogging after rainfall has affected traffic on the road.",
        "Heavy waterlogging is forcing vehicles to move slowly.",
        "The main road is flooded and residents are facing difficulties.",
        "Rainwater has accumulated on the road and walking is difficult.",
        "Waterlogging is causing a long traffic jam on the road.",
    ],
    "mixed": [
        "Road par heavy waterlogging hai aur traffic badly affected hai.",
        "Rain ke baad road paani mein doobi hui hai aur vehicles slow hain.",
        "Main road par waterlogging hai aur public ko problem ho rahi hai.",
        "Rain water road par jama hai aur pedestrians ke liye walking difficult hai.",
        "Waterlogging ki wajah se road par heavy traffic jam hai.",
    ],
}


OTHER = {
    "hi": [
        "इलाके में नागरिक सुविधा से जुड़ी समस्या है और निरीक्षण की जरूरत है।",
        "सार्वजनिक स्थान पर बुनियादी नागरिक सुविधा ठीक से काम नहीं कर रही है।",
        "इलाके की नागरिक व्यवस्था में समस्या के कारण लोगों को परेशानी हो रही है।",
        "सार्वजनिक infrastructure में खराबी की शिकायत दर्ज कराई जा रही है।",
        "नागरिक सुविधा से जुड़ी समस्या को जल्द ठीक करने की जरूरत है।",
    ],
    "hinglish": [
        "area mein civic facility ki problem hai aur inspection ki zarurat hai.",
        "public place par basic civic facility properly kaam nahi kar rahi.",
        "civic system ki problem ki wajah se logon ko dikkat ho rahi hai.",
        "public infrastructure mein issue hai aur complaint raise karni hai.",
        "civic facility ki problem ko jaldi resolve karne ki zarurat hai.",
    ],
    "en": [
        "There is a civic facility problem in the area that needs inspection.",
        "A basic public facility is not functioning properly.",
        "People are facing difficulties because of a civic infrastructure problem.",
        "There is an issue with public infrastructure that needs attention.",
        "The civic facility problem should be resolved as soon as possible.",
    ],
    "mixed": [
        "Area mein civic facility ki problem hai aur inspection required hai.",
        "Public place par basic civic facility properly work nahi kar rahi.",
        "Civic infrastructure issue ki wajah se logon ko problem ho rahi hai.",
        "Public infrastructure mein issue hai aur authorities ko inspect karna chahiye.",
        "Civic facility ki problem ko jaldi resolve karna required hai.",
    ],
}


BASE_TEXTS = {
    "open_damaged_manhole": MANHOLE,
    "damaged_missing_road_sign": SIGN,
    "road_waterlogging": WATERLOGGING,
    "other_civic_issue": OTHER,
}


LOCATION_PHRASES = {
    "hi": [
        "यह समस्या {} में है।",
        "यह घटना {} क्षेत्र में सामने आई है।",
        "स्थानीय लोगों ने {} में इसकी शिकायत की है।",
        "{} में इस समस्या पर ध्यान देने की जरूरत है।",
    ],
    "hinglish": [
        "Ye problem {} mein hai.",
        "Ye issue {} area mein report hua hai.",
        "Local residents ne {} mein iski complaint ki hai.",
        "{} mein is problem par attention chahiye.",
    ],
    "en": [
        "This issue is in {}.",
        "The problem was reported in {}.",
        "Residents reported this issue in {}.",
        "Attention is needed for this issue in {}.",
    ],
    "mixed": [
        "Ye issue {} mein report hua hai.",
        "Local residents ne {} mein complaint ki hai.",
        "{} area mein is problem par attention chahiye.",
        "This civic issue {} mein hai.",
    ],
}


ROAD_PHRASES = {
    "hi": [
        "यह {} पर है।",
        "समस्या {} पर देखी गई है।",
        "यह घटना {} मार्ग पर सामने आई है।",
        "{} सड़क पर यह समस्या बनी हुई है।",
    ],
    "hinglish": [
        "Ye {} par hai.",
        "Problem {} par dekhi gayi hai.",
        "Ye issue {} route par report hua hai.",
        "{} road par problem abhi bhi hai.",
    ],
    "en": [
        "It is located on {}.",
        "The problem was observed on {}.",
        "The issue was reported along {}.",
        "The problem remains on {}.",
    ],
    "mixed": [
        "Ye {} par located hai.",
        "Problem {} par observe hui hai.",
        "Issue {} route par report hua hai.",
        "{} road par problem abhi bhi present hai.",
    ],
}


LANDMARK_PHRASES = {
    "hi": [
        "यह {} के पास है।",
        "समस्या {} के नजदीक देखी गई है।",
        "{} के आसपास के लोगों ने इसकी सूचना दी है।",
    ],
    "hinglish": [
        "Ye {} ke paas hai.",
        "Problem {} ke nearby dekhi gayi hai.",
        "{} ke aas paas residents ne report kiya hai.",
    ],
    "en": [
        "It is near {}.",
        "The problem was observed near {}.",
        "Residents around {} reported the issue.",
    ],
    "mixed": [
        "Ye {} ke paas report hua hai.",
        "Problem {} ke nearby observe hui hai.",
        "{} ke aas paas residents ne issue report kiya.",
    ],
}


SEVERITY = {
    "open_damaged_manhole": ["high", "critical", "medium", "high"],
    "damaged_missing_road_sign": ["medium", "high", "low", "high"],
    "road_waterlogging": ["medium", "high", "critical", "medium"],
    "other_civic_issue": ["low", "medium", "high", "low"],
}


RISK = {
    "open_damaged_manhole": [
        "public_safety",
        "life_safety",
        "traffic_disruption",
        "public_safety",
    ],
    "damaged_missing_road_sign": [
        "traffic_disruption",
        "public_safety",
        "none",
        "traffic_disruption",
    ],
    "road_waterlogging": [
        "traffic_disruption",
        "property_damage",
        "life_safety",
        "public_safety",
    ],
    "other_civic_issue": [
        "none",
        "property_damage",
        "public_safety",
        "none",
    ],
}


def build_record(record_number, category, language, base_index, context_index, pattern):
    base = BASE_TEXTS[category][language][base_index]

    location, road, landmark = CONTEXTS[context_index]

    text_parts = [base]

    entities = {
        "location": [],
        "road": [],
        "landmark": [],
    }

    if pattern & 1:
        phrase = LOCATION_PHRASES[language][
            (base_index + context_index) % len(LOCATION_PHRASES[language])
        ]
        text_parts.append(phrase.format(location))
        entities["location"].append(location)

    if pattern & 2:
        phrase = ROAD_PHRASES[language][
            (base_index + context_index) % len(ROAD_PHRASES[language])
        ]
        text_parts.append(phrase.format(road))
        entities["road"].append(road)

    if pattern & 4:
        phrase = LANDMARK_PHRASES[language][
            (base_index + context_index) % len(LANDMARK_PHRASES[language])
        ]
        text_parts.append(phrase.format(landmark))
        entities["landmark"].append(landmark)

    # If no entity pattern is selected, keep the complaint natural.
    text = " ".join(text_parts)

    severity_index = (
        base_index + context_index + pattern
    ) % len(SEVERITY[category])

    risk_index = (
        base_index + context_index + pattern
    ) % len(RISK[category])

    return {
        "id": f"cvki_{record_number:05d}",
        "text": text,
        "language": language,
        "category": category,
        "severity": SEVERITY[category][severity_index],
        "risk": RISK[category][risk_index],
        "entities": entities,
    }


def generate_category(category):
    records = []
    seen = set()

    # Deterministic combinations.
    combinations = product(
        range(5),       # base text
        range(4),       # language
        range(10),      # location/road/landmark context
        range(1, 8),    # entity combinations
    )

    for combo_index, (base_index, language_index, context_index, pattern) in enumerate(
        combinations
    ):
        language = LANGUAGES[language_index]

        record = build_record(
            record_number=0,
            category=category,
            language=language,
            base_index=base_index,
            context_index=context_index,
            pattern=pattern,
        )

        text = record["text"]

        if text in seen:
            continue

        seen.add(text)
        records.append(record)

        if len(records) >= TARGET_PER_CATEGORY:
            break

    if len(records) < TARGET_PER_CATEGORY:
        raise RuntimeError(
            f"Could only generate {len(records)} unique records "
            f"for {category}; required {TARGET_PER_CATEGORY}."
        )

    return records


def main():
    all_records = []
    global_seen = set()

    record_number = 1

    print("\n--- CVKI NLP Dataset Generator ---")

    for category in CATEGORIES:
        category_records = generate_category(category)

        for record in category_records:
            if record["text"] in global_seen:
                raise RuntimeError(
                    f"Global duplicate detected: {record['text']}"
                )

            global_seen.add(record["text"])

            record["id"] = f"cvki_{record_number:05d}"
            all_records.append(record)
            record_number += 1

        print(
            f"{category}: {len(category_records)} unique records"
        )

    with OUTPUT_PATH.open("w", encoding="utf-8") as f:
        for record in all_records:
            f.write(
                json.dumps(
                    record,
                    ensure_ascii=False,
                )
                + "\n"
            )

    print("\nGeneration completed.")
    print(f"Total records: {len(all_records)}")
    print(f"Output: {OUTPUT_PATH}")
    print(f"Unique texts: {len(global_seen)}")


if __name__ == "__main__":
    main()