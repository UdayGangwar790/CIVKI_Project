import json
from pathlib import Path


DATASET_PATH = (
    Path(__file__).resolve().parent.parent / "dataset_103_entity_candidate.jsonl"
)


def make_record(
    number,
    text,
    language,
    category,
    severity,
    risk,
    location=None,
    road=None,
    landmark=None,
):
    return {
        "id": f"complaint_{number:04d}",
        "text": text,
        "language": language,
        "category": category,
        "severity": severity,
        "risk": risk,
        "entities": {
            "location": [location] if location else [],
            "road": [road] if road else [],
            "landmark": [landmark] if landmark else [],
        },
    }


PILOT_DATA = []


# ============================================================
# OPEN / DAMAGED MANHOLE
# ============================================================

MANHOLE = [
    (
        "सड़क पर खुला हुआ मैनहोल है और लोग गिर सकते हैं।",
        "hi", "high", "public_safety",
        None, "सड़क", None
    ),
    (
        "मेरे इलाके में manhole खुला पड़ा है, कोई भी गिर सकता है।",
        "hinglish", "high", "public_safety",
        "मेरा इलाका", None, None
    ),
    (
        "There is an open manhole on the road and pedestrians may fall.",
        "en", "high", "public_safety",
        None, "road", None
    ),
    (
        "Yahan road par manhole open hai aur anyone can fall into it.",
        "mixed", "high", "public_safety",
        "Yahan", "road", None
    ),

    (
        "खुला मैनहोल सड़क के किनारे है और रात में दिखाई नहीं देता।",
        "hi", "critical", "life_safety",
        None, "सड़क", None
    ),
    (
        "Road ke side mein open manhole hai, night mein bilkul visible nahi hai.",
        "hinglish", "critical", "life_safety",
        None, "Road", None
    ),
    (
        "An uncovered manhole is difficult to see at night and is dangerous.",
        "en", "critical", "life_safety",
        None, "road", None
    ),
    (
        "Open manhole road ke paas hai, especially at night it is very risky.",
        "mixed", "critical", "life_safety",
        None, "road", None
    ),

    (
        "मैनहोल का ढक्कन टूटा हुआ है और सड़क पर गड्ढा बन गया है।",
        "hi", "high", "public_safety",
        None, "सड़क", None
    ),
    (
        "Manhole ka cover broken hai aur road par dangerous hole ban gaya hai.",
        "hinglish", "high", "public_safety",
        None, "road", None
    ),
    (
        "The manhole cover is broken and has created a dangerous opening.",
        "en", "high", "public_safety",
        None, None, None
    ),
    (
        "Manhole cover toot gaya hai aur road par open gap bana hua hai.",
        "mixed", "high", "public_safety",
        None, "road", None
    ),

    (
        "सड़क के पास मैनहोल का ढक्कन गायब है।",
        "hi", "medium", "public_safety",
        None, "सड़क", None
    ),
    (
        "Yahan manhole ka cover missing hai but area mein traffic kam hai.",
        "hinglish", "medium", "public_safety",
        "Yahan", None, None
    ),
    (
        "A manhole cover is missing near the roadside.",
        "en", "medium", "public_safety",
        None, "roadside", None
    ),
    (
        "Roadside par manhole ka cover missing hai, please check it.",
        "mixed", "medium", "public_safety",
        None, "Roadside", None
    ),

    (
        "गली में पुराना मैनहोल खुला हुआ है लेकिन आसपास कोई ट्रैफिक नहीं है।",
        "hi", "low", "none",
        None, "गली", None
    ),
    (
        "Local lane mein old manhole open hai, abhi traffic bahut low hai.",
        "hinglish", "low", "none",
        None, "Local lane", None
    ),
    (
        "An old manhole is open in a quiet residential lane.",
        "en", "low", "none",
        None, "residential lane", None
    ),
    (
        "Residential lane mein old open manhole hai but traffic very low hai.",
        "mixed", "low", "none",
        None, "Residential lane", None
    ),

    (
        "मैनहोल के आसपास सड़क की सतह भी क्षतिग्रस्त हो गई है।",
        "hi", "medium", "property_damage",
        None, "सड़क", None
    ),
    (
        "Open manhole ke around road surface bhi damage ho gayi hai.",
        "hinglish", "medium", "property_damage",
        None, "road", None
    ),
    (
        "The road surface around the open manhole is also damaged.",
        "en", "medium", "property_damage",
        None, "road surface", None
    ),
    (
        "Manhole ke around road surface damaged hai and vehicles may be affected.",
        "mixed", "medium", "property_damage",
        None, "road surface", None
    ),

    (
        "खुले मैनहोल की वजह से वाहनों को रास्ता बदलना पड़ रहा है।",
        "hi", "high", "traffic_disruption",
        None, "रास्ता", None
    ),
    (
        "Open manhole ki wajah se vehicles ko alternate route lena pad raha hai.",
        "hinglish", "high", "traffic_disruption",
        None, "alternate route", None
    ),
]


# ============================================================
# DAMAGED / MISSING ROAD SIGN
# ============================================================

ROAD_SIGN = [
    (
        "सड़क का चेतावनी संकेत टूटा हुआ है।",
        "hi", "medium", "public_safety",
        None, "सड़क", None
    ),
    (
        "Road ka warning sign damaged hai aur clearly visible nahi hai.",
        "hinglish", "medium", "public_safety",
        None, "Road", None
    ),
    (
        "The warning road sign is damaged and not clearly visible.",
        "en", "medium", "public_safety",
        None, "road", None
    ),
    (
        "Warning sign damaged hai and drivers ko properly visible nahi hai.",
        "mixed", "medium", "public_safety",
        None, "road", None
    ),

    (
        "सड़क का साइन बोर्ड गिर गया है।",
        "hi", "high", "traffic_disruption",
        None, "सड़क", None
    ),
    (
        "Road sign board gir gaya hai aur drivers confuse ho rahe hain.",
        "hinglish", "high", "traffic_disruption",
        None, "Road", None
    ),
    (
        "The road sign has fallen and is confusing drivers.",
        "en", "high", "traffic_disruption",
        None, "road", None
    ),
    (
        "Sign board gir gaya hai, so drivers ko direction samajh nahi aa rahi.",
        "mixed", "high", "traffic_disruption",
        None, "road", None
    ),

    (
        "रात में टूटा हुआ रोड साइन दिखाई नहीं देता।",
        "hi", "high", "public_safety",
        None, "रोड", None
    ),
    (
        "Damaged road sign night mein visible nahi hota.",
        "hinglish", "high", "public_safety",
        None, "road", None
    ),
    (
        "The damaged road sign is not visible at night.",
        "en", "high", "public_safety",
        None, "road", None
    ),
    (
        "Road sign night mein visible nahi hai and accident ka risk hai.",
        "mixed", "high", "public_safety",
        None, "Road", None
    ),

    (
        "पुराना साइन बोर्ड खराब है लेकिन सड़क पर यातायात बहुत कम है।",
        "hi", "low", "none",
        None, "सड़क", None
    ),
    (
        "Old sign board damaged hai but traffic abhi bahut low hai.",
        "hinglish", "low", "none",
        None, "road", None
    ),
    (
        "An old road sign is damaged on a quiet street.",
        "en", "low", "none",
        None, "street", None
    ),
    (
        "Old road sign damaged hai but area mein traffic low hai.",
        "mixed", "low", "none",
        "area", "road", None
    ),

    (
        "साइन बोर्ड टूटने से वाहन चालकों को गलत दिशा मिल रही है।",
        "hi", "high", "traffic_disruption",
        None, "सड़क", None
    ),
    (
        "Broken sign ki wajah se drivers wrong direction mein ja rahe hain.",
        "hinglish", "high", "traffic_disruption",
        None, "road", None
    ),
    (
        "A broken sign is causing drivers to take the wrong direction.",
        "en", "high", "traffic_disruption",
        None, "road", None
    ),
    (
        "Broken sign ki wajah se drivers ko wrong direction mil rahi hai.",
        "mixed", "high", "traffic_disruption",
        None, "road", None
    ),

    (
        "सड़क का साइन बोर्ड क्षतिग्रस्त है और उसे बदलने की जरूरत है।",
        "hi", "medium", "property_damage",
        None, "सड़क", None
    ),
    (
        "Damaged sign board ko replace karne ki zarurat hai.",
        "hinglish", "medium", "property_damage",
        None, "road", None
    ),
    (
        "The damaged road sign needs to be replaced.",
        "en", "medium", "property_damage",
        None, "road", None
    ),
    (
        "Damaged sign ko replace karna chahiye because it is unsafe.",
        "mixed", "medium", "property_damage",
        None, "road", None
    ),

    (
        "रोड साइन का एक हिस्सा गायब है।",
        "hi", "medium", "public_safety",
        None, "रोड", None
    ),
    (
        "Road sign ka important part missing hai.",
        "hinglish", "medium", "public_safety",
        None, "Road", None
    ),
]


# ============================================================
# ROAD WATERLOGGING
# ============================================================

WATERLOGGING = [
    (
        "सड़क पर बहुत ज्यादा पानी भर गया है।",
        "hi", "high", "traffic_disruption",
        None, "सड़क", None
    ),
    (
        "Road par bahut zyada waterlogging ho gayi hai.",
        "hinglish", "high", "traffic_disruption",
        None, "Road", None
    ),
    (
        "There is severe waterlogging on the road.",
        "en", "high", "traffic_disruption",
        None, "road", None
    ),
    (
        "Road pe heavy waterlogging hai and traffic move nahi kar pa raha.",
        "mixed", "high", "traffic_disruption",
        None, "Road", None
    ),

    (
        "बारिश के बाद सड़क पूरी तरह पानी में डूब गई है।",
        "hi", "critical", "life_safety",
        None, "सड़क", None
    ),
    (
        "Heavy rain ke baad road completely waterlogged ho gayi hai.",
        "hinglish", "critical", "life_safety",
        None, "road", None
    ),
    (
        "The road is completely flooded after heavy rain.",
        "en", "critical", "life_safety",
        None, "road", None
    ),
    (
        "Heavy rain ke baad road completely flood ho gayi hai and people are stuck.",
        "mixed", "critical", "life_safety",
        None, "road", None
    ),

    (
        "गली में थोड़ा पानी जमा है लेकिन आवागमन जारी है।",
        "hi", "low", "none",
        None, "गली", None
    ),
    (
        "Lane mein thoda waterlogging hai but traffic abhi normal hai.",
        "hinglish", "low", "none",
        None, "Lane", None
    ),
    (
        "There is minor waterlogging but traffic is still moving.",
        "en", "low", "none",
        None, "road", None
    ),
    (
        "Lane mein little waterlogging hai but movement normal hai.",
        "mixed", "low", "none",
        None, "Lane", None
    ),

    (
        "पानी भरने से सड़क की सतह खराब हो रही है।",
        "hi", "medium", "property_damage",
        None, "सड़क", None
    ),
    (
        "Waterlogging ki wajah se road surface damage ho rahi hai.",
        "hinglish", "medium", "property_damage",
        None, "road surface", None
    ),
    (
        "Waterlogging is damaging the road surface.",
        "en", "medium", "property_damage",
        None, "road surface", None
    ),
    (
        "Paani bharne ki wajah se road surface damage ho rahi hai.",
        "mixed", "medium", "property_damage",
        None, "road surface", None
    ),

    (
        "पानी भरने के कारण ट्रैफिक जाम हो गया है।",
        "hi", "high", "traffic_disruption",
        None, "सड़क", None
    ),
    (
        "Waterlogging ke karan traffic jam ho gaya hai.",
        "hinglish", "high", "traffic_disruption",
        None, "road", None
    ),
    (
        "Waterlogging has caused a traffic jam.",
        "en", "high", "traffic_disruption",
        None, "road", None
    ),
    (
        "Waterlogging ki wajah se traffic jam ho gaya hai.",
        "mixed", "high", "traffic_disruption",
        None, "road", None
    ),

    (
        "पानी सड़क से दुकानों के सामने तक पहुंच गया है।",
        "hi", "high", "property_damage",
        None, "सड़क", None
    ),
    (
        "Water road se shops ke entrance tak aa gaya hai.",
        "hinglish", "high", "property_damage",
        None, "road", None
    ),
    (
        "Flood water has reached the entrances of nearby shops.",
        "en", "high", "property_damage",
        None, "road", None
    ),
    (
        "Water shops ke entrance tak aa gaya hai and property damage ka risk hai.",
        "mixed", "high", "property_damage",
        None, "road", None
    ),

    (
        "सड़क पर बारिश का पानी जमा है और पैदल चलना मुश्किल है।",
        "hi", "medium", "public_safety",
        None, "सड़क", None
    ),
]


# ============================================================
# OTHER CIVIC ISSUE
# ============================================================

OTHER_CIVIC = [
    (
        "सड़क की स्ट्रीट लाइट खराब है।",
        "hi", "medium", "public_safety",
        None, "सड़क", None
    ),
    (
        "Street light kaam nahi kar rahi hai.",
        "hinglish", "medium", "public_safety",
        None, "street", None
    ),
    (
        "The street light is not working.",
        "en", "medium", "public_safety",
        None, "street", None
    ),
    (
        "Street light kaam nahi kar rahi and road dark hai.",
        "mixed", "high", "public_safety",
        None, "road", None
    ),

    (
        "सड़क पर कूड़ा जमा है।",
        "hi", "low", "none",
        None, "सड़क", None
    ),
    (
        "Roadside par garbage bahut jama hai.",
        "hinglish", "low", "none",
        None, "Roadside", None
    ),
    (
        "Garbage has accumulated near the roadside.",
        "en", "low", "none",
        None, "roadside", None
    ),
    (
        "Roadside par garbage hai and cleaning ki zarurat hai.",
        "mixed", "low", "none",
        None, "Roadside", None
    ),

    (
        "फुटपाथ का एक हिस्सा टूट गया है।",
        "hi", "medium", "public_safety",
        None, "फुटपाथ", None
    ),
    (
        "Footpath ka ek part broken hai.",
        "hinglish", "medium", "public_safety",
        None, "Footpath", None
    ),
    (
        "A section of the footpath is broken.",
        "en", "medium", "public_safety",
        None, "footpath", None
    ),
    (
        "Footpath ka section broken hai and pedestrians ko problem ho rahi hai.",
        "mixed", "medium", "public_safety",
        None, "Footpath", None
    ),

    (
        "सड़क किनारे पेड़ गिर गया है और रास्ता बंद है।",
        "hi", "high", "traffic_disruption",
        None, "सड़क", None
    ),
    (
        "Roadside tree gir gaya hai aur road block hai.",
        "hinglish", "high", "traffic_disruption",
        None, "road", None
    ),
    (
        "A fallen tree is blocking the road.",
        "en", "high", "traffic_disruption",
        None, "road", None
    ),
    (
        "Roadside tree gir gaya hai and traffic completely blocked hai.",
        "mixed", "high", "traffic_disruption",
        None, "road", None
    ),

    (
        "नाली की सफाई नहीं हुई है।",
        "hi", "low", "none",
        None, "नाली", None
    ),
    (
        "Drain ki cleaning nahi hui hai.",
        "hinglish", "low", "none",
        None, "Drain", None
    ),
    (
        "The roadside drain has not been cleaned.",
        "en", "low", "none",
        None, "roadside drain", None
    ),
    (
        "Drain cleaning nahi hui hai and water flow slow hai.",
        "mixed", "medium", "property_damage",
        None, "Drain", None
    ),

    (
        "सड़क पर बिजली का खंभा क्षतिग्रस्त है और गिरने का खतरा है।",
        "hi", "critical", "life_safety",
        None, "सड़क", None
    ),
    (
        "Electric pole damaged hai aur girne ka risk hai.",
        "hinglish", "critical", "life_safety",
        None, "road", None
    ),
    (
        "A damaged electric pole may fall and cause serious harm.",
        "en", "critical", "life_safety",
        None, "road", None
    ),
    (
        "Electric pole damaged hai and falling ka serious risk hai.",
        "mixed", "critical", "life_safety",
        None, "road", None
    ),

    (
        "सार्वजनिक जगह पर पानी की पाइपलाइन लीक हो रही है।",
        "hi", "medium", "property_damage",
        None, None, None
    ),
    (
        "Public area mein water pipeline leak ho rahi hai.",
        "hinglish", "medium", "property_damage",
        "Public area", None, None
    ),
]


# ============================================================
# BUILD DATASET
# ============================================================

ALL_GROUPS = [
    ("manhole", MANHOLE),
    ("road_sign", ROAD_SIGN),
    ("waterlogging", WATERLOGGING),
    ("other", OTHER_CIVIC),
]


CATEGORY_MAP = {
    "manhole": "open_damaged_manhole",
    "road_sign": "damaged_missing_road_sign",
    "waterlogging": "road_waterlogging",
    "other": "other_civic_issue",
}


number = 1

for group_name, group in ALL_GROUPS:

    for item in group:

        (
            text,
            language,
            severity,
            risk,
            location,
            road,
            landmark,
        ) = item

        PILOT_DATA.append(
            make_record(
                number=number,
                text=text,
                language=language,
                category=CATEGORY_MAP[group_name],
                severity=severity,
                risk=risk,
                location=location,
                road=road,
                landmark=landmark,
            )
        )

        number += 1


def main():

    print("\n--- CVKI NLP Entity-Aware Pilot Generator ---")

    if DATASET_PATH.exists() and DATASET_PATH.stat().st_size > 0:
        print("ERROR: dataset.jsonl is not empty.")
        print("Generation stopped to prevent accidental overwrite.")
        print(f"Existing dataset: {DATASET_PATH}")
        return

    with open(
        DATASET_PATH,
        "w",
        encoding="utf-8",
    ) as f:

        for record in PILOT_DATA:

            f.write(
                json.dumps(
                    record,
                    ensure_ascii=False,
                )
                + "\n"
            )

    print(f"Generated records: {len(PILOT_DATA)}")
    print(f"Dataset: {DATASET_PATH}")


if __name__ == "__main__":
    main()