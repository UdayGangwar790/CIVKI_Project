from pathlib import Path
import json
import random


DATA_DIR = Path(__file__).resolve().parent.parent
OUTPUT_PATH = DATA_DIR / "dataset_cvki_training.jsonl"

random.seed(20261024)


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


COMPLAINTS = {
    "open_damaged_manhole": {
        "hi": [
            "सड़क पर मैनहोल का ढक्कन खुला हुआ है और दुर्घटना का खतरा बना हुआ है।",
            "मैनहोल क्षतिग्रस्त है और इसे तुरंत ठीक करने की जरूरत है।",
            "खुला मैनहोल राहगीरों के लिए काफी खतरनाक हो गया है।",
            "सड़क के बीच मैनहोल का कवर गायब है जिससे वाहन और पैदल यात्री प्रभावित हो रहे हैं।",
            "काफी समय से खुला पड़ा मैनहोल लोगों के लिए परेशानी का कारण बना हुआ है।",
        ],
        "hinglish": [
            "road par manhole ka cover missing hai aur accident ka risk hai.",
            "manhole khula hua hai aur pedestrians ke liye dangerous ho gaya hai.",
            "road ke beech damaged manhole ki wajah se logon ko dikkat ho rahi hai.",
            "manhole ka dhakkan toot gaya hai aur ise jaldi repair karna chahiye.",
            "kaafi time se open manhole ki wajah se traffic aur pedestrians dono affected hain.",
        ],
        "en": [
            "A manhole is open on the road and poses a serious safety risk.",
            "The manhole cover is damaged and needs immediate repair.",
            "An open manhole has become dangerous for pedestrians.",
            "The missing manhole cover is creating a hazard for road users.",
            "A damaged manhole has been causing problems for commuters for several days.",
        ],
        "mixed": [
            "Road par manhole ka cover missing hai and people are facing safety issues.",
            "Open manhole ki wajah se pedestrians are at risk.",
            "The manhole damaged hai aur road users ko problem ho rahi hai.",
            "Manhole ka cover toot gaya hai and traffic movement is affected.",
            "Road ke beech open manhole hai, please repair it urgently.",
        ],
    },

    "damaged_missing_road_sign": {
        "hi": [
            "सड़क का ट्रैफिक साइन टूट गया है और चालकों को परेशानी हो रही है।",
            "महत्वपूर्ण सड़क संकेत गायब है जिससे वाहन चालकों को दिशा समझने में दिक्कत हो रही है।",
            "टूटा हुआ ट्रैफिक बोर्ड अभी तक बदला नहीं गया है।",
            "सड़क पर लगा संकेत क्षतिग्रस्त है और रात में दिखाई नहीं देता।",
            "रोड साइन खराब होने के कारण यातायात व्यवस्था प्रभावित हो रही है।",
        ],
        "hinglish": [
            "road ka traffic sign toot gaya hai aur drivers ko dikkat ho rahi hai.",
            "important road sign missing hai jiski wajah se vehicles confuse ho rahe hain.",
            "traffic board damage hai aur abhi tak replace nahi hua.",
            "road sign raat mein clearly visible nahi hai aur accident ka risk hai.",
            "signboard kharab hone ki wajah se traffic movement affect ho raha hai.",
        ],
        "en": [
            "The traffic sign on the road is damaged and confusing drivers.",
            "An important road sign is missing and needs to be replaced.",
            "The damaged traffic board has not been repaired yet.",
            "The road sign is barely visible at night and may cause accidents.",
            "A missing road sign is affecting traffic movement in the area.",
        ],
        "mixed": [
            "Road ka traffic sign damaged hai and drivers are facing confusion.",
            "Important sign missing hai, please replace it soon.",
            "The traffic board toot gaya hai aur vehicles ko direction samajhne mein problem hai.",
            "Road sign clearly visible nahi hai and this can cause accidents.",
            "Signboard damaged hai and traffic safety is being affected.",
        ],
    },

    "road_waterlogging": {
        "hi": [
            "बारिश के बाद सड़क पर काफी पानी जमा हो गया है और यातायात प्रभावित है।",
            "मुख्य सड़क पर जलभराव के कारण लोगों को आने-जाने में परेशानी हो रही है।",
            "सड़क पर कई घंटे से पानी जमा है और वाहन धीरे चल रहे हैं।",
            "जल निकासी ठीक नहीं होने के कारण सड़क पर लगातार पानी भरा हुआ है।",
            "भारी जलभराव के कारण सड़क का एक हिस्सा लगभग बंद हो गया है।",
        ],
        "hinglish": [
            "road par heavy waterlogging hai aur traffic bahut slow ho gaya hai.",
            "main road par paani jama hai aur logon ko aane jaane mein problem ho rahi hai.",
            "kaafi time se road par waterlogging hai aur vehicles slowly move kar rahe hain.",
            "drainage proper nahi hai isliye road par baar baar paani bhar raha hai.",
            "heavy rain ke baad road ka ek part almost block ho gaya hai.",
        ],
        "en": [
            "Heavy waterlogging on the road is affecting traffic movement.",
            "Water has accumulated on the main road and commuters are facing difficulties.",
            "The road has remained flooded for several hours and vehicles are moving slowly.",
            "Poor drainage is causing repeated waterlogging on the road.",
            "Severe waterlogging has blocked part of the road.",
        ],
        "mixed": [
            "Road par heavy waterlogging hai and traffic movement is badly affected.",
            "Main road par paani jama hai and people are facing problems.",
            "The road flooded hai aur vehicles very slowly move kar rahe hain.",
            "Poor drainage ki wajah se road par baar baar waterlogging ho rahi hai.",
            "Heavy rain ke baad road ka ek section blocked hai.",
        ],
    },

    "other_civic_issue": {
        "hi": [
            "इलाके में नागरिक सुविधा से जुड़ी समस्या सामने आई है और निरीक्षण की जरूरत है।",
            "स्थानीय लोगों ने क्षेत्र में एक नागरिक समस्या की शिकायत की है।",
            "इस इलाके में सार्वजनिक सुविधा से संबंधित समस्या लंबे समय से बनी हुई है।",
            "नागरिकों को क्षेत्र की खराब व्यवस्था के कारण परेशानी हो रही है।",
            "स्थानीय स्तर पर नागरिक सुविधा की स्थिति में सुधार की आवश्यकता है।",
        ],
        "hinglish": [
            "area mein civic facility se related problem hai aur inspection ki zarurat hai.",
            "local residents ne civic issue ki complaint ki hai.",
            "public facility ki problem kaafi time se solve nahi hui hai.",
            "area ki civic condition ki wajah se local people ko problem ho rahi hai.",
            "civic facility ko improve karne ki zarurat hai.",
        ],
        "en": [
            "Residents have reported a civic issue in the area.",
            "A public facility problem has been reported by local residents.",
            "The civic issue has remained unresolved for some time.",
            "Residents are facing difficulties because of poor civic infrastructure.",
            "The area requires attention to improve its civic facilities.",
        ],
        "mixed": [
            "Area mein civic issue hai and local residents are facing problems.",
            "Public facility ki condition poor hai and authorities need to inspect it.",
            "Civic problem resolve nahi hui hai and residents are still affected.",
            "Local area mein civic infrastructure ka issue hai and action is required.",
            "Public facility damaged hai and people are asking for repair.",
        ],
    },
}


SEVERITY_RISK = {
    "open_damaged_manhole": [
        ("high", "public_safety"),
        ("critical", "life_safety"),
        ("medium", "public_safety"),
    ],
    "damaged_missing_road_sign": [
        ("high", "public_safety"),
        ("medium", "traffic_disruption"),
        ("high", "traffic_disruption"),
    ],
    "road_waterlogging": [
        ("medium", "traffic_disruption"),
        ("high", "public_safety"),
        ("critical", "life_safety"),
        ("medium", "public_safety"),
    ],
    "other_civic_issue": [
        ("low", "none"),
        ("medium", "property_damage"),
        ("medium", "public_safety"),
    ],
}


def add_context(text, language, location, road, landmark, variant):
    choices = []

    if variant % 3 == 0:
        choices = [
            f" यह समस्या {location} में देखी गई है।",
            f" Residents ने {location} में इसकी शिकायत की है।",
            f" The issue was reported in {location}.",
        ]
    elif variant % 3 == 1:
        choices = [
            f" समस्या {road} पर दर्ज की गई है।",
            f" यह issue {road} route par report hua hai।",
            f" The complaint was reported along {road}.",
        ]
    else:
        choices = [
            f" यह समस्या {landmark} के पास है।",
            f" Issue {landmark} ke nearby dekha gaya hai।",
            f" The issue was noticed near {landmark}.",
        ]

    return text + random.choice(choices)


def main():
    records = []
    target_per_category = 125

    for category, languages in COMPLAINTS.items():
        for i in range(target_per_category):
            language = random.choice(list(languages.keys()))
            base_text = random.choice(languages[language])

            location, road, landmark = random.choice(CONTEXTS)

            text = add_context(
                base_text,
                language,
                location,
                road,
                landmark,
                i,
            )

            entities = {
                "location": [],
                "road": [],
                "landmark": [],
            }

            if location.lower() in text.lower():
                entities["location"] = [location]

            if road.lower() in text.lower():
                entities["road"] = [road]

            if landmark.lower() in text.lower():
                entities["landmark"] = [landmark]

            severity, risk = random.choice(
                SEVERITY_RISK[category]
            )

            record_id = f"cvki_train_{len(records) + 1:05d}"

            records.append({
                "id": record_id,
                "text": text,
                "language": language,
                "category": category,
                "severity": severity,
                "risk": risk,
                "entities": entities,
            })

    random.shuffle(records)

    seen = set()
    unique_records = []

    for record in records:
        if record["text"] not in seen:
            seen.add(record["text"])
            unique_records.append(record)

    with open(
        OUTPUT_PATH,
        "w",
        encoding="utf-8",
    ) as f:
        for record in unique_records:
            f.write(
                json.dumps(
                    record,
                    ensure_ascii=False,
                )
                + "\n"
            )

    print("--- CVKI Training Dataset Generator ---")
    print(f"Generated records : {len(unique_records)}")
    print(f"Output             : {OUTPUT_PATH}")
    print(f"Unique texts       : {len(seen)}")


if __name__ == "__main__":
    main()