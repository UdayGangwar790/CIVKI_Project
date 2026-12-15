from pathlib import Path
import json
import random


DATA_DIR = Path(__file__).resolve().parent.parent
OUTPUT_PATH = DATA_DIR / "dataset_cvki_training_v2.jsonl"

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
            "सड़क पर मैनहोल का ढक्कन खुला है। इसे जल्द ठीक कराया जाए।",
            "मैनहोल का ढक्कन टूट गया है और राहगीरों के लिए खतरा बना हुआ है।",
            "सड़क के बीच खुला मैनहोल दुर्घटना का कारण बन सकता है।",
            "मैनहोल क्षतिग्रस्त होने से लोगों को आने-जाने में परेशानी हो रही है।",
            "काफी समय से मैनहोल खुला पड़ा है और इसकी मरम्मत नहीं हुई है।",
            "मैनहोल का कवर गायब है, कृपया तत्काल कार्रवाई की जाए।",
            "रात में खुला मैनहोल दिखाई नहीं देता और हादसे का खतरा रहता है।",
            "क्षतिग्रस्त मैनहोल की वजह से सड़क पर चलना मुश्किल हो रहा है।",
        ],
        "hinglish": [
            "road par manhole ka cover khula hai, please ise jaldi repair karein.",
            "manhole ka dhakkan toot gaya hai aur pedestrians ke liye danger hai.",
            "road ke beech open manhole hai, accident ho sakta hai.",
            "damaged manhole ki wajah se logon ko aane jaane mein dikkat ho rahi hai.",
            "kaafi time se manhole open pada hai aur abhi tak repair nahi hua.",
            "manhole ka cover missing hai, is par urgent action chahiye.",
            "raat mein open manhole clearly nahi dikhta aur accident ka risk hai.",
            "manhole damaged hone ki wajah se road users ko problem ho rahi hai.",
        ],
        "en": [
            "The manhole cover is open and needs to be repaired soon.",
            "The manhole cover is broken and poses a danger to pedestrians.",
            "An open manhole in the middle of the road could cause an accident.",
            "A damaged manhole is making it difficult for people to pass safely.",
            "The manhole has been left open for a long time without repair.",
            "The manhole cover is missing and requires urgent attention.",
            "The open manhole is difficult to see at night and could cause an accident.",
            "A damaged manhole is creating a safety problem for road users.",
        ],
        "mixed": [
            "Road par manhole ka cover open hai and it needs urgent repair.",
            "Manhole ka dhakkan toot gaya hai and pedestrians are at risk.",
            "There is an open manhole on the road aur accident ho sakta hai.",
            "Damaged manhole ki wajah se people are having difficulty crossing the road.",
            "Manhole ka cover missing hai and immediate action is needed.",
            "Open manhole raat mein clearly visible nahi hai and it is dangerous.",
        ],
    },

    "damaged_missing_road_sign": {
        "hi": [
            "सड़क का ट्रैफिक साइन टूट गया है और इसे बदलने की जरूरत है।",
            "महत्वपूर्ण सड़क संकेत गायब है, जिससे वाहन चालकों को परेशानी हो रही है।",
            "ट्रैफिक बोर्ड क्षतिग्रस्त है और अभी तक इसकी मरम्मत नहीं हुई है।",
            "सड़क का संकेत रात में ठीक से दिखाई नहीं देता और दुर्घटना का खतरा है।",
            "टूटा हुआ रोड साइन यातायात व्यवस्था को प्रभावित कर रहा है।",
            "दिशा बताने वाला साइन बोर्ड गायब है और वाहन चालक भ्रमित हो रहे हैं।",
            "क्षतिग्रस्त ट्रैफिक संकेत को जल्द बदलने की आवश्यकता है।",
            "रोड साइन खराब होने के कारण इस मार्ग पर वाहन चालकों को दिक्कत हो रही है।",
        ],
        "hinglish": [
            "road ka traffic sign toot gaya hai aur ise replace karna chahiye.",
            "important road sign missing hai aur drivers ko problem ho rahi hai.",
            "traffic board damaged hai aur abhi tak repair nahi hua.",
            "road sign raat mein clearly visible nahi hai aur accident ka risk hai.",
            "broken road sign ki wajah se traffic movement affect ho raha hai.",
            "direction wala signboard missing hai aur drivers confuse ho rahe hain.",
            "damaged traffic sign ko jaldi replace karne ki zarurat hai.",
            "road sign kharab hone se vehicles ko direction samajhne mein dikkat hai.",
        ],
        "en": [
            "The traffic sign on the road is broken and needs replacement.",
            "An important road sign is missing and drivers are facing problems.",
            "The traffic board is damaged and has not been repaired yet.",
            "The road sign is not clearly visible at night and may cause an accident.",
            "A broken road sign is affecting traffic movement.",
            "The directional signboard is missing and drivers are getting confused.",
            "The damaged traffic sign needs to be replaced soon.",
            "Drivers are having difficulty because the road sign is damaged.",
        ],
        "mixed": [
            "Road ka traffic sign damaged hai and it needs replacement.",
            "Important road sign missing hai aur drivers are facing problems.",
            "Traffic board toot gaya hai and it has not been repaired.",
            "Road sign raat mein visible nahi hai and accident ka risk hai.",
            "Broken sign ki wajah se traffic movement affect ho raha hai.",
            "Direction wala sign missing hai and drivers confuse ho rahe hain.",
        ],
    },

    "road_waterlogging": {
        "hi": [
            "बारिश के बाद सड़क पर काफी पानी जमा हो गया है और यातायात प्रभावित है।",
            "मुख्य सड़क पर जलभराव के कारण लोगों को आने-जाने में परेशानी हो रही है।",
            "सड़क पर कई घंटे से पानी जमा है और वाहन धीरे चल रहे हैं।",
            "जल निकासी की समस्या के कारण सड़क पर बार-बार पानी भर रहा है।",
            "भारी जलभराव के कारण सड़क का एक हिस्सा बंद हो गया है।",
            "बारिश का पानी सड़क पर जमा होने से यातायात बाधित हो रहा है।",
            "सड़क पर पानी इतना जमा है कि पैदल निकलना मुश्किल हो गया है।",
            "जलभराव के कारण वाहन चालकों को इस मार्ग पर काफी परेशानी हो रही है।",
        ],
        "hinglish": [
            "heavy rain ke baad road par bahut paani jama ho gaya hai aur traffic affected hai.",
            "main road par waterlogging ki wajah se logon ko aane jaane mein problem ho rahi hai.",
            "road par kai ghante se paani jama hai aur vehicles slowly move kar rahe hain.",
            "poor drainage ki wajah se road par baar baar waterlogging ho rahi hai.",
            "heavy waterlogging ke kaaran road ka ek part block ho gaya hai.",
            "rain water road par jama hai aur traffic movement disturb ho raha hai.",
            "road par itna paani hai ki pedestrians ko nikalne mein dikkat ho rahi hai.",
            "waterlogging ki wajah se drivers ko is route par kaafi problem ho rahi hai.",
        ],
        "en": [
            "Heavy rain has caused significant waterlogging on the road and traffic is affected.",
            "Waterlogging on the main road is causing problems for commuters.",
            "Water has remained on the road for several hours and vehicles are moving slowly.",
            "Poor drainage is causing repeated waterlogging on the road.",
            "Severe waterlogging has blocked part of the road.",
            "Rainwater has accumulated on the road and traffic movement is disrupted.",
            "The water level on the road is making it difficult for pedestrians to pass.",
            "Waterlogging is causing significant problems for drivers using this route.",
        ],
        "mixed": [
            "Heavy rain ke baad road par waterlogging hai and traffic is badly affected.",
            "Main road par paani jama hai aur commuters are facing problems.",
            "Road par several hours se paani hai and vehicles slowly move kar rahe hain.",
            "Poor drainage ki wajah se repeated waterlogging ho rahi hai.",
            "Heavy waterlogging ke kaaran road ka ek part blocked hai.",
            "Rainwater road par jama hai and traffic movement disturb ho raha hai.",
        ],
    },

    "other_civic_issue": {
        "hi": [
            "इलाके में सार्वजनिक सुविधा से जुड़ी समस्या सामने आई है और निरीक्षण की जरूरत है।",
            "स्थानीय लोगों ने क्षेत्र में नागरिक सुविधा की समस्या की शिकायत की है।",
            "सार्वजनिक सुविधा की खराब स्थिति के कारण लोगों को परेशानी हो रही है।",
            "इलाके की नागरिक व्यवस्था में सुधार की आवश्यकता है।",
            "स्थानीय नागरिकों ने लंबे समय से चली आ रही सुविधा संबंधी समस्या की शिकायत की है।",
            "क्षेत्र में सार्वजनिक सुविधा की स्थिति ठीक नहीं है और कार्रवाई की जरूरत है।",
            "नागरिकों को खराब सार्वजनिक व्यवस्था के कारण रोज परेशानी उठानी पड़ रही है।",
            "इस क्षेत्र में नागरिक सुविधा से जुड़ी समस्या का समाधान किया जाना चाहिए।",
        ],
        "hinglish": [
            "area mein public facility se related problem hai aur inspection ki zarurat hai.",
            "local residents ne civic facility ki problem ki complaint ki hai.",
            "public facility ki poor condition ki wajah se logon ko dikkat ho rahi hai.",
            "area ki civic व्यवस्था ko improve karne ki zarurat hai.",
            "local people ne kaafi time se chal rahi civic problem ki complaint ki hai.",
            "public facility ki condition theek nahi hai aur action chahiye.",
            "poor civic व्यवस्था ki wajah se residents ko daily problem ho rahi hai.",
            "area ki civic facility se related issue ko resolve karna chahiye.",
        ],
        "en": [
            "Residents have reported a problem with a public facility in the area.",
            "Local residents have complained about the condition of a civic facility.",
            "Poor public infrastructure is causing difficulties for residents.",
            "The civic facilities in the area require improvement.",
            "Residents have reported an unresolved problem with a public facility.",
            "The condition of a public facility in the area requires attention.",
            "People are facing daily difficulties because of poor civic infrastructure.",
            "The reported civic facility issue needs to be addressed.",
        ],
        "mixed": [
            "Area mein public facility ka issue hai and residents are facing problems.",
            "Local residents ne civic facility ki complaint ki hai and action is needed.",
            "Public facility ki condition poor hai aur people are facing difficulties.",
            "Civic infrastructure mein problem hai and the area needs attention.",
            "Residents ne facility issue report kiya hai and it is still unresolved.",
            "Public facility ki condition theek nahi hai and authorities need to act.",
        ],
    },
}


# Severity/risk is tied to the actual complaint wording,
# rather than being completely random.
LABELS = {
    "open_damaged_manhole": [
        ("high", "public_safety"),
        ("high", "public_safety"),
        ("critical", "life_safety"),
        ("medium", "public_safety"),
    ],
    "damaged_missing_road_sign": [
        ("high", "public_safety"),
        ("high", "traffic_disruption"),
        ("medium", "traffic_disruption"),
        ("high", "traffic_disruption"),
    ],
    "road_waterlogging": [
        ("medium", "traffic_disruption"),
        ("medium", "traffic_disruption"),
        ("high", "public_safety"),
        ("critical", "life_safety"),
    ],
    "other_civic_issue": [
        ("low", "none"),
        ("low", "none"),
        ("medium", "property_damage"),
        ("medium", "public_safety"),
    ],
}


def add_location(text, language, location):
    if language == "hi":
        return f"{text} यह समस्या {location} में देखी गई है।"

    if language == "hinglish":
        return f"{text} Ye problem {location} mein report hui hai."

    if language == "en":
        return f"{text} The issue was reported in {location}."

    return f"{text} Ye issue {location} mein report hua hai and residents are affected."


def add_road(text, language, road):
    if language == "hi":
        return f"{text} समस्या {road} पर दर्ज की गई है।"

    if language == "hinglish":
        return f"{text} Ye issue {road} par report hua hai."

    if language == "en":
        return f"{text} The issue was reported along {road}."

    return f"{text} Problem {road} par hai and traffic is affected."


def add_landmark(text, language, landmark):
    if language == "hi":
        return f"{text} यह समस्या {landmark} के पास है।"

    if language == "hinglish":
        return f"{text} Ye issue {landmark} ke paas hai."

    if language == "en":
        return f"{text} The issue was noticed near {landmark}."

    return f"{text} Ye issue {landmark} ke nearby hai."


def main():
    records = []
    target_per_category = 125

    for category, languages in COMPLAINTS.items():

        for _ in range(target_per_category):

            language = random.choice(
                list(languages.keys())
            )

            base_text = random.choice(
                languages[language]
            )

            location, road, landmark = random.choice(
                CONTEXTS
            )

            context_type = random.choice(
                ["location", "road", "landmark"]
            )

            if context_type == "location":
                text = add_location(
                    base_text,
                    language,
                    location,
                )
            elif context_type == "road":
                text = add_road(
                    base_text,
                    language,
                    road,
                )
            else:
                text = add_landmark(
                    base_text,
                    language,
                    landmark,
                )

            entities = {
                "location": [],
                "road": [],
                "landmark": [],
            }

            if context_type == "location":
                entities["location"] = [location]

            elif context_type == "road":
                entities["road"] = [road]

            else:
                entities["landmark"] = [landmark]

            severity, risk = random.choice(
                LABELS[category]
            )

            record_id = (
                f"cvki_v2_{len(records) + 1:05d}"
            )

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

    print("--- CVKI Training Dataset V2 Generator ---")
    print(f"Generated records : {len(unique_records)}")
    print(f"Output             : {OUTPUT_PATH}")
    print(f"Unique texts       : {len(seen)}")


if __name__ == "__main__":
    main()