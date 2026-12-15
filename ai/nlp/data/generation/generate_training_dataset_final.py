from pathlib import Path
import json
import random


DATA_DIR = Path(__file__).resolve().parent.parent
OUTPUT_PATH = DATA_DIR / "dataset_cvki_final_4000.jsonl"

random.seed(2026)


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
    ("Agra", "Agra-Mathura Road", "Agra Cantt"),
    ("Varanasi", "Ring Road", "Varanasi Junction"),
    ("Prayagraj", "Civil Lines Road", "Prayagraj Junction"),
    ("Aligarh", "GT Road", "Aligarh Junction"),
    ("Mathura", "Mathura Road", "Mathura Junction"),
    ("Faridabad", "Mathura Road", "Faridabad Railway Station"),
    ("Ghaziabad", "Delhi-Meerut Expressway", "Hapur Road"),
    ("Noida", "Noida-Greater Noida Expressway", "Sector 62"),
    ("Lucknow", "Kanpur Road", "Charbagh Railway Station"),
    ("Kanpur", "Mall Road", "Kanpur Central"),
]


LANGUAGES = ["hi", "hinglish", "en", "mixed"]


TEMPLATES = {
    "open_damaged_manhole": {
        "hi": [
            "सड़क किनारे मैनहोल का ढक्कन खुला पड़ा है और लोगों के लिए खतरा बना हुआ है।",
            "मैनहोल का कवर टूट गया है और इसे जल्द बदलने की जरूरत है।",
            "खुले मैनहोल के कारण पैदल चलने वालों को काफी परेशानी हो रही है।",
            "सड़क पर क्षतिग्रस्त मैनहोल दुर्घटना का कारण बन सकता है।",
            "मैनहोल कई दिनों से खुला है और अभी तक इसकी मरम्मत नहीं हुई है।",
            "टूटा हुआ मैनहोल कवर सड़क पर सुरक्षा की गंभीर समस्या पैदा कर रहा है।",
            "बारिश के बाद खुले मैनहोल के आसपास की स्थिति और खतरनाक हो गई है।",
            "रात में खुला मैनहोल दिखाई नहीं देता और किसी के गिरने का डर है।",
            "मैनहोल का ढक्कन सड़क से हट गया है और रास्ता असुरक्षित हो गया है।",
            "खुले मैनहोल के कारण वाहन और पैदल यात्री दोनों जोखिम में हैं।",
        ],
        "hinglish": [
            "road ke side manhole ka cover khula pada hai aur logon ke liye danger hai.",
            "manhole ka cover toot gaya hai aur ise jaldi replace karna chahiye.",
            "open manhole ki wajah se pedestrians ko kaafi problem ho rahi hai.",
            "road par damaged manhole accident ka reason ban sakta hai.",
            "manhole kai din se open hai aur abhi tak repair nahi hua.",
            "broken manhole cover road par serious safety problem create kar raha hai.",
            "baarish ke baad open manhole ke around situation aur risky ho gayi hai.",
            "raat mein open manhole clearly visible nahi hai aur koi gir sakta hai.",
            "manhole ka dhakkan road se hat gaya hai aur area unsafe ho gaya hai.",
            "open manhole ki wajah se vehicles aur pedestrians dono risk mein hain.",
        ],
        "en": [
            "An open manhole beside the road is creating a serious safety hazard.",
            "The manhole cover is broken and needs to be replaced soon.",
            "Pedestrians are facing difficulty because the manhole is left open.",
            "The damaged manhole on the road may cause an accident.",
            "The manhole has been open for several days without repair.",
            "A broken manhole cover is creating a serious safety problem on the road.",
            "The open manhole has become more dangerous after rainfall.",
            "The open manhole is difficult to see at night and someone could fall into it.",
            "The manhole cover has moved away from the road and the area is unsafe.",
            "The open manhole is putting both vehicles and pedestrians at risk.",
        ],
        "mixed": [
            "Open manhole ki wajah se pedestrians ko serious safety risk ho raha hai.",
            "Manhole ka cover broken hai and ise jaldi replace karna chahiye.",
            "Road par open manhole hai aur accident ka risk bana hua hai.",
            "Damaged manhole ki wajah se pedestrians ko kaafi problem ho rahi hai.",
            "Manhole kai din se open hai but abhi tak repair nahi hua.",
            "Broken manhole cover road par serious safety issue create kar raha hai.",
            "Rain ke baad open manhole aur zyada dangerous ho gaya hai.",
            "Raat mein manhole clearly visible nahi hota aur koi gir sakta hai.",
            "Manhole ka cover road se hat gaya hai and area unsafe hai.",
            "Open manhole ki wajah se vehicles aur pedestrians dono unsafe hain.",
        ],
    },

    "damaged_missing_road_sign": {
        "hi": [
            "सड़क का ट्रैफिक साइन टूट गया है और इसे बदलने की जरूरत है।",
            "दिशा बताने वाला बोर्ड गायब है जिससे वाहन चालक भ्रमित हो रहे हैं।",
            "क्षतिग्रस्त रोड साइन के कारण सही दिशा समझने में परेशानी हो रही है।",
            "ट्रैफिक संकेत दिखाई नहीं दे रहा है और दुर्घटना का जोखिम बढ़ गया है।",
            "सड़क किनारे लगा चेतावनी बोर्ड टूट चुका है।",
            "रोड साइन खराब होने के कारण रात में इसे पढ़ना मुश्किल है।",
            "महत्वपूर्ण दिशा संकेत गायब होने से यातायात प्रभावित हो रहा है।",
            "टूटा हुआ ट्रैफिक साइन सड़क उपयोगकर्ताओं के लिए भ्रम पैदा कर रहा है।",
            "सड़क का चेतावनी संकेत गिर गया है और इसे दोबारा लगाना जरूरी है।",
            "साइन बोर्ड क्षतिग्रस्त है और चालकों को पर्याप्त जानकारी नहीं मिल रही है।",
        ],
        "hinglish": [
            "traffic sign toot gaya hai aur ise replace karne ki zarurat hai.",
            "direction wala board missing hai aur drivers confuse ho rahe hain.",
            "damaged road sign ki wajah se correct direction samajhna difficult hai.",
            "traffic sign visible nahi hai aur accident ka risk badh gaya hai.",
            "roadside warning board toot gaya hai aur ise change karna chahiye.",
            "road sign damaged hai aur night mein ise read karna difficult hai.",
            "important direction sign missing hai aur traffic affect ho raha hai.",
            "broken traffic sign road users ko confuse kar raha hai.",
            "warning sign gir gaya hai aur ise dobara install karna zaruri hai.",
            "damaged sign ki wajah se drivers ko proper information nahi mil rahi.",
        ],
        "en": [
            "The traffic sign is damaged and needs to be replaced.",
            "A missing direction board is causing confusion for drivers.",
            "The damaged road sign is making the correct direction difficult to identify.",
            "The traffic sign is not visible and the accident risk has increased.",
            "A roadside warning board is broken and should be replaced.",
            "The damaged road sign is difficult to read at night.",
            "A missing direction sign is affecting traffic movement.",
            "The broken traffic sign is causing confusion among road users.",
            "A warning sign has fallen and needs to be installed again.",
            "The damaged sign is not providing enough information to drivers.",
        ],
        "mixed": [
            "Traffic sign damaged hai and ise replace karna zaruri hai.",
            "Direction board missing hai aur drivers confuse ho rahe hain.",
            "Damaged road sign ki wajah se correct direction samajhna difficult hai.",
            "Traffic sign visible nahi hai and accident ka risk badh gaya hai.",
            "Roadside warning board broken hai aur ise change karna chahiye.",
            "Road sign damaged hai and night mein read karna difficult hai.",
            "Important direction sign missing hai aur traffic affect ho raha hai.",
            "Broken traffic sign road users ko confuse kar raha hai.",
            "Warning sign gir gaya hai and ise dobara install karna chahiye.",
            "Damaged sign ki wajah se drivers ko proper information nahi mil rahi.",
        ],
    },

    "road_waterlogging": {
        "hi": [
            "बारिश के बाद सड़क पर पानी जमा हो गया है और यातायात प्रभावित हो रहा है।",
            "सड़क पर काफी जलभराव है जिससे पैदल चलना मुश्किल हो गया है।",
            "पानी जमा होने के कारण वाहन चालकों को परेशानी हो रही है।",
            "लगातार जलभराव के कारण इस मार्ग पर यातायात धीमा हो गया है।",
            "सड़क पर जमा पानी दुकानों और आसपास के क्षेत्रों तक पहुंच रहा है।",
            "जलभराव के कारण सड़क का एक हिस्सा इस्तेमाल करना मुश्किल है।",
            "बारिश का पानी निकल नहीं रहा है और सड़क पर लगातार जमा है।",
            "गहरे जलभराव के कारण दोपहिया वाहन चालकों के लिए रास्ता जोखिम भरा है।",
            "सड़क पर पानी कई घंटों से जमा है और सामान्य यातायात बाधित है।",
            "जलभराव के कारण पैदल यात्रियों को वैकल्पिक रास्ता लेना पड़ रहा है।",
        ],
        "hinglish": [
            "baarish ke baad road par waterlogging ho gayi hai aur traffic affect ho raha hai.",
            "road par kaafi paani jama hai aur pedestrians ke liye chalna difficult hai.",
            "paani jama hone ki wajah se drivers ko problem ho rahi hai.",
            "continuous waterlogging ki wajah se traffic movement slow ho gaya hai.",
            "road ka paani shops aur nearby areas tak pahunch raha hai.",
            "waterlogging ki wajah se road ka ek part use karna difficult hai.",
            "rain water drain nahi ho raha aur road par continuously jama hai.",
            "deep waterlogging ki wajah se two-wheeler riders ke liye route risky hai.",
            "road par paani kai hours se jama hai aur traffic disturb ho raha hai.",
            "waterlogging ki wajah se pedestrians ko alternate route lena pad raha hai.",
        ],
        "en": [
            "Rainwater has accumulated on the road and traffic movement is affected.",
            "Heavy waterlogging is making it difficult for pedestrians to pass.",
            "Standing water on the road is causing problems for drivers.",
            "Continuous waterlogging has slowed traffic movement on the route.",
            "Accumulated water is reaching nearby shops and surrounding areas.",
            "Waterlogging has made part of the road difficult to use.",
            "Rainwater is not draining properly and remains on the road.",
            "Deep waterlogging is making the route risky for two-wheeler riders.",
            "Water has remained on the road for several hours and traffic is disrupted.",
            "Waterlogging is forcing pedestrians to use an alternate route.",
        ],
        "mixed": [
            "Rain ke baad road par waterlogging ho gayi hai and traffic affect ho raha hai.",
            "Road par heavy paani jama hai aur pedestrians ke liye pass karna difficult hai.",
            "Standing water ki wajah se drivers ko road par problem ho rahi hai.",
            "Continuous waterlogging se traffic movement slow ho gaya hai.",
            "Road ka accumulated water nearby shops tak pahunch raha hai.",
            "Waterlogging ki wajah se road ka ek part properly use nahi ho raha.",
            "Rainwater drain nahi ho raha and road par continuously jama hai.",
            "Deep waterlogging ki wajah se two-wheeler riders ke liye route risky hai.",
            "Road par paani several hours se jama hai aur traffic disturb ho raha hai.",
            "Waterlogging ki wajah se pedestrians ko alternate route lena pad raha hai.",
        ],
    },

    "other_civic_issue": {
        "hi": [
            "सड़क किनारे स्ट्रीट लाइट खराब है और रात में क्षेत्र अंधेरा रहता है।",
            "नाली जाम होने के कारण गंदा पानी सड़क पर फैल रहा है।",
            "कूड़ा नियमित रूप से नहीं उठाया जा रहा है और गंदगी जमा है।",
            "फुटपाथ का हिस्सा टूट गया है और पैदल चलने वालों को परेशानी है।",
            "सीवर लाइन से पानी बाहर आ रहा है और बदबू फैल रही है।",
            "सार्वजनिक स्थान पर कचरा जमा होने से लोगों को परेशानी हो रही है।",
            "सड़क किनारे का फुटपाथ क्षतिग्रस्त है और चलना मुश्किल है।",
            "खराब स्ट्रीट लाइट के कारण रात में दृश्यता कम हो जाती है।",
            "जाम नाली के कारण बारिश का पानी ठीक से नहीं निकल पा रहा है।",
            "क्षतिग्रस्त फुटपाथ के कारण बुजुर्गों और बच्चों को चलने में दिक्कत होती है।",
        ],
        "hinglish": [
            "roadside street light kharab hai aur raat mein area dark rehta hai.",
            "drain block hone ki wajah se dirty water road par spread ho raha hai.",
            "garbage regular collect nahi ho raha aur area mein kachra jama hai.",
            "footpath ka ek part toot gaya hai aur pedestrians ko problem hai.",
            "sewer line se paani bahar aa raha hai aur bad smell spread ho rahi hai.",
            "public place par garbage jama hai aur residents ko problem ho rahi hai.",
            "roadside footpath damaged hai aur walk karna difficult ho raha hai.",
            "street light kharab hone ki wajah se night visibility low hai.",
            "blocked drain ki wajah se rain water properly drain nahi ho raha.",
            "damaged footpath ki wajah se elderly aur children ko dikkat hoti hai.",
        ],
        "en": [
            "A streetlight near the road is not working, leaving the area dark at night.",
            "A blocked drain is causing dirty water to spread onto the road.",
            "Garbage is not being collected regularly and waste is accumulating.",
            "Part of the footpath is broken and pedestrians are facing difficulty.",
            "Water is leaking from a sewer line and causing a bad smell nearby.",
            "Garbage has accumulated in a public area and residents are facing problems.",
            "The roadside footpath is damaged and difficult to use.",
            "A faulty streetlight is reducing visibility on the road at night.",
            "A blocked drain is preventing rainwater from flowing away properly.",
            "A damaged footpath is making it difficult for elderly people and children to walk.",
        ],
        "mixed": [
            "Roadside street light kharab hai and raat mein area dark rehta hai.",
            "Blocked drain ki wajah se dirty water road par spread ho raha hai.",
            "Garbage regular collect nahi ho raha and area mein waste jama hai.",
            "Footpath ka part broken hai aur pedestrians ko problem ho rahi hai.",
            "Sewer line se water leak ho raha hai and bad smell aa rahi hai.",
            "Public area mein garbage jama hai aur residents ko dikkat ho rahi hai.",
            "Roadside footpath damaged hai and walking difficult ho rahi hai.",
            "Faulty street light ki wajah se night visibility low hai.",
            "Blocked drain ki wajah se rainwater properly drain nahi ho raha.",
            "Damaged footpath elderly people aur children ke liye difficult hai.",
        ],
    },
}


PREFIXES = {
    "hi": [
        "कृपया इस समस्या पर ध्यान दें।",
        "कृपया जल्द कार्रवाई की जाए।",
        "स्थानीय लोगों ने इसकी शिकायत की है।",
        "इस समस्या का समाधान जल्द किया जाना चाहिए।",
    ],
    "hinglish": [
        "Please is issue par jaldi action lein.",
        "Is problem ko urgently check karna chahiye.",
        "Local residents ne iski complaint ki hai.",
        "Please ise jaldi resolve kiya jaye.",
    ],
    "en": [
        "Please look into this issue.",
        "Immediate action is requested.",
        "Local residents have reported this problem.",
        "The issue needs to be resolved soon.",
    ],
    "mixed": [
        "Please is issue ko jaldi check karein.",
        "Is problem par immediate action zaruri hai.",
        "Local residents ne ye issue report kiya hai.",
        "Please isse jaldi resolve kiya jaye.",
    ],
}


def classify_severity_risk(category, text):
    t = text.lower()

    if category == "open_damaged_manhole":
        if any(x in t for x in [
            "danger", "dangerous", "serious", "risk",
            "hazard", "accident", "खतरा", "गंभीर", "दुर्घटना"
        ]):
            return "critical", "life_safety"
        return "high", "public_safety"

    if category == "damaged_missing_road_sign":
        if any(x in t for x in [
            "accident", "दुर्घटना", "risk", "खतरा"
        ]):
            return "high", "public_safety"
        return "medium", "traffic_disruption"

    if category == "road_waterlogging":
        if any(x in t for x in [
            "deep", "risk", "risky", "गहरे", "जोखिम"
        ]):
            return "high", "public_safety"
        return "medium", "traffic_disruption"

    if any(x in t for x in [
        "sewer", "bad smell", "dirty water",
        "सीवर", "बदबू", "गंदा पानी"
    ]):
        return "medium", "public_safety"

    if any(x in t for x in [
        "streetlight", "street light", "dark",
        "visibility", "अंधेरा", "दृश्यता"
    ]):
        return "medium", "public_safety"

    if any(x in t for x in [
        "garbage", "waste", "कचरा", "गंदगी"
    ]):
        return "low", "none"

    if any(x in t for x in [
        "footpath", "फुटपाथ"
    ]):
        return "medium", "public_safety"

    if any(x in t for x in [
        "drain", "नाली"
    ]):
        return "medium", "property_damage"

    return "low", "none"


def add_context(text, language, context):
    location, road, landmark = context

    mode = random.choice([
        "location",
        "road",
        "landmark",
    ])

    if mode == "location":
        suffixes = {
            "hi": [
                f" यह समस्या {location} में देखी गई है।",
                f" यह शिकायत {location} से मिली है।",
            ],
            "hinglish": [
                f" Ye problem {location} mein dekhi gayi hai.",
                f" Ye complaint {location} se report hui hai.",
            ],
            "en": [
                f" The issue was observed in {location}.",
                f" This complaint was reported in {location}.",
            ],
            "mixed": [
                f" Ye problem {location} mein observe hui hai.",
                f" Ye complaint {location} se report hui hai.",
            ],
        }

        return (
            text + random.choice(suffixes[language]),
            {
                "location": [location],
                "road": [],
                "landmark": [],
            },
        )

    if mode == "road":
        suffixes = {
            "hi": [
                f" समस्या {road} पर दर्ज की गई है।",
                f" यह शिकायत {road} से मिली है।",
            ],
            "hinglish": [
                f" Ye issue {road} par report hua hai.",
                f" Problem {road} par dekhi gayi hai.",
            ],
            "en": [
                f" The issue was reported along {road}.",
                f" This problem was observed on {road}.",
            ],
            "mixed": [
                f" Problem {road} par report hui hai.",
                f" Ye issue {road} par observe hua hai.",
            ],
        }

        return (
            text + random.choice(suffixes[language]),
            {
                "location": [],
                "road": [road],
                "landmark": [],
            },
        )

    suffixes = {
        "hi": [
            f" यह समस्या {landmark} के पास है।",
            f" यह शिकायत {landmark} के आसपास की है।",
        ],
        "hinglish": [
            f" Ye issue {landmark} ke paas hai.",
            f" Ye problem {landmark} ke nearby hai.",
        ],
        "en": [
            f" The issue was noticed near {landmark}.",
            f" This complaint concerns the area near {landmark}.",
        ],
        "mixed": [
            f" Ye problem {landmark} ke paas hai.",
            f" Ye issue {landmark} ke nearby report hua hai.",
        ],
    }

    return (
        text + random.choice(suffixes[language]),
        {
            "location": [],
            "road": [],
            "landmark": [landmark],
        },
    )


def build_candidate(category, language, template, context):
    text = template

    if random.random() < 0.35:
        prefix = random.choice(PREFIXES[language])
        text = prefix + " " + text

    text, entities = add_context(
        text,
        language,
        context,
    )

    severity, risk = classify_severity_risk(
        category,
        text,
    )

    return {
        "text": text.strip(),
        "language": language,
        "category": category,
        "severity": severity,
        "risk": risk,
        "entities": entities,
    }


def main():
    records = []
    seen_texts = set()

    target_per_category = 1000

    for category, language_templates in TEMPLATES.items():
        candidates = []

        for language in LANGUAGES:
            templates = language_templates[language]

            for template in templates:
                for context in CONTEXTS:
                    for _ in range(8):
                        record = build_candidate(
                            category,
                            language,
                            template,
                            context,
                        )

                        key = record["text"].lower()

                        if key in seen_texts:
                            continue

                        seen_texts.add(key)
                        candidates.append(record)

        random.shuffle(candidates)

        language_buckets = {
            language: [
                item
                for item in candidates
                if item["language"] == language
            ]
            for language in LANGUAGES
        }

        selected = []

        # 250 records per language = 1000/category
        for language in LANGUAGES:
            bucket = language_buckets[language]

            if len(bucket) < 250:
                raise RuntimeError(
                    f"Not enough unique records for "
                    f"{category}/{language}: "
                    f"{len(bucket)}"
                )

            selected.extend(
                bucket[:250]
            )

        random.shuffle(selected)

        if len(selected) != target_per_category:
            raise RuntimeError(
                f"{category} produced "
                f"{len(selected)} records instead of "
                f"{target_per_category}"
            )

        records.extend(selected)

        print(
            f"{category}: "
            f"{len(selected)} records"
        )

    random.shuffle(records)

    final_records = []

    for index, record in enumerate(
        records,
        start=1,
    ):
        final_records.append({
            "id": f"cvki_final_{index:05d}",
            **record,
        })

    OUTPUT_PATH.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    with OUTPUT_PATH.open(
        "w",
        encoding="utf-8",
    ) as file:
        for record in final_records:
            file.write(
                json.dumps(
                    record,
                    ensure_ascii=False,
                )
                + "\n"
            )

    print("\n--- CVKI FINAL DATASET GENERATOR ---")
    print(f"Total records : {len(final_records)}")
    print(f"Output        : {OUTPUT_PATH}")

    unique_texts = len({
        record["text"]
        for record in final_records
    })

    print(
        f"Unique texts  : {unique_texts}"
    )

    print("\nCategory distribution:")

    category_counts = {}

    for record in final_records:
        category = record["category"]
        category_counts[category] = (
            category_counts.get(category, 0) + 1
        )

    for category, count in category_counts.items():
        print(f"{category}: {count}")

    print("\nLanguage distribution:")

    language_counts = {}

    for record in final_records:
        language = record["language"]
        language_counts[language] = (
            language_counts.get(language, 0) + 1
        )

    for language, count in language_counts.items():
        print(f"{language}: {count}")

    print("\nGeneration completed successfully.")


if __name__ == "__main__":
    main()