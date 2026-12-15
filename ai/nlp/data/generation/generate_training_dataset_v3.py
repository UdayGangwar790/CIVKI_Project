from pathlib import Path
import json
import random


DATA_DIR = Path(__file__).resolve().parent.parent
OUTPUT_PATH = DATA_DIR / "dataset_cvki_training_v3.jsonl"

random.seed(42)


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


LANGUAGES = ["hi", "hinglish", "en", "mixed"]


TEMPLATES = {
    "open_damaged_manhole": {
        "hi": [
            "सड़क किनारे मैनहोल का ढक्कन खुला है और पैदल चलने वालों के लिए खतरा बना हुआ है।",
            "मैनहोल का ढक्कन टूट गया है और उसे तुरंत बदलने की जरूरत है।",
            "खुला मैनहोल दुर्घटना का कारण बन सकता है और आसपास के लोगों को परेशानी हो रही है।",
            "सड़क पर खुला मैनहोल होने से वाहन और पैदल यात्री दोनों जोखिम में हैं।",
            "मैनहोल कई दिनों से खुला पड़ा है और अभी तक इसकी मरम्मत नहीं हुई है।",
            "टूटा हुआ मैनहोल कवर सड़क पर गंभीर सुरक्षा समस्या पैदा कर रहा है।",
            "मैनहोल का हिस्सा क्षतिग्रस्त है और बारिश के बाद खतरा और बढ़ गया है।",
            "खुले मैनहोल के कारण रात में लोगों के गिरने की आशंका है।",
        ],
        "hinglish": [
            "road ke side manhole ka cover khula hai aur pedestrians ke liye danger hai.",
            "manhole ka dhakkan toot gaya hai aur ise jaldi replace karna chahiye.",
            "open manhole ki wajah se accident ka risk bana hua hai.",
            "sadak par khula manhole hone se vehicles aur pedestrians dono unsafe hain.",
            "manhole kai din se open pada hai aur abhi tak repair nahi hua.",
            "toota hua manhole cover safety problem create kar raha hai.",
            "manhole damaged hai aur baarish ke baad situation aur risky ho gayi hai.",
            "raat mein open manhole ki wajah se log gir sakte hain.",
        ],
        "en": [
            "An open manhole near the road is creating a serious safety hazard for pedestrians.",
            "The manhole cover is broken and needs to be replaced urgently.",
            "A damaged manhole is increasing the risk of accidents in the area.",
            "The open manhole is unsafe for both vehicles and pedestrians.",
            "The manhole has been open for several days and has not been repaired.",
            "A broken manhole cover is creating a dangerous condition on the road.",
            "The damaged manhole becomes more hazardous after rainfall.",
            "The open manhole is difficult to notice at night and may cause someone to fall.",
        ],
        "mixed": [
            "Open manhole ki wajah se pedestrians ko safety risk ho raha hai.",
            "Manhole ka cover broken hai and ise urgently replace karna chahiye.",
            "Road par open manhole hai aur accident ka risk kaafi high hai.",
            "Damaged manhole ki wajah se vehicles aur pedestrians dono unsafe hain.",
            "Manhole kai din se open hai but abhi tak repair nahi hua.",
            "Broken manhole cover road par serious safety problem create kar raha hai.",
            "Rain ke baad damaged manhole aur zyada dangerous ho gaya hai.",
            "Raat mein open manhole clearly visible nahi hota aur accident ho sakta hai.",
        ],
    },

    "damaged_missing_road_sign": {
        "hi": [
            "सड़क का ट्रैफिक साइन टूट गया है और इसे बदलने की जरूरत है।",
            "दिशा बताने वाला बोर्ड गायब है जिससे वाहन चालक भ्रमित हो रहे हैं।",
            "क्षतिग्रस्त रोड साइन के कारण चालकों को सही दिशा समझने में परेशानी हो रही है।",
            "ट्रैफिक संकेत दिखाई नहीं दे रहा है और दुर्घटना का जोखिम बढ़ गया है।",
            "सड़क किनारे लगा चेतावनी बोर्ड टूट चुका है और उसे बदलना जरूरी है।",
            "रोड साइन का बोर्ड काफी खराब हो गया है और रात में दिखाई नहीं देता।",
            "महत्वपूर्ण दिशा संकेत गायब होने से इस मार्ग पर यातायात प्रभावित हो रहा है।",
            "टूटा हुआ ट्रैफिक साइन सड़क उपयोगकर्ताओं के लिए भ्रम की स्थिति पैदा कर रहा है।",
        ],
        "hinglish": [
            "traffic sign toot gaya hai aur ise replace karne ki zarurat hai.",
            "direction wala board missing hai aur drivers confuse ho rahe hain.",
            "damaged road sign ki wajah se drivers ko direction samajhne mein problem ho rahi hai.",
            "traffic sign clearly visible nahi hai aur accident ka risk badh gaya hai.",
            "roadside warning board toot gaya hai aur ise change karna chahiye.",
            "road sign kaafi damaged hai aur raat mein visible nahi hota.",
            "important direction sign missing hai aur traffic affect ho raha hai.",
            "broken traffic sign ki wajah se road users confuse ho rahe hain.",
        ],
        "en": [
            "The traffic sign is damaged and needs to be replaced.",
            "A missing direction board is causing confusion for drivers.",
            "The damaged road sign is making it difficult for drivers to identify the correct direction.",
            "The traffic sign is not clearly visible and the accident risk has increased.",
            "A roadside warning board is broken and should be replaced.",
            "The road sign is badly damaged and cannot be seen clearly at night.",
            "A missing direction sign is affecting traffic movement on the route.",
            "The broken traffic sign is causing confusion among road users.",
        ],
        "mixed": [
            "Traffic sign damaged hai and ise replace karna zaruri hai.",
            "Direction board missing hai aur drivers confuse ho rahe hain.",
            "Damaged road sign ki wajah se correct direction samajhna difficult hai.",
            "Traffic sign visible nahi hai and accident ka risk badh gaya hai.",
            "Roadside warning board broken hai aur ise change karna chahiye.",
            "Road sign badly damaged hai and night mein visible nahi hota.",
            "Important direction sign missing hai aur traffic movement affect ho raha hai.",
            "Broken traffic sign road users ko confuse kar raha hai.",
        ],
    },

    "road_waterlogging": {
        "hi": [
            "बारिश के बाद सड़क पर पानी जमा हो गया है और यातायात प्रभावित हो रहा है।",
            "सड़क पर काफी जलभराव है जिससे पैदल चलना मुश्किल हो गया है।",
            "पानी सड़क पर जमा होने के कारण वाहन चालकों को परेशानी हो रही है।",
            "लगातार जलभराव के कारण इस मार्ग पर यातायात धीमा हो गया है।",
            "सड़क पर जमा पानी दुकानों और आसपास के क्षेत्रों तक पहुंच रहा है।",
            "जलभराव के कारण सड़क का एक हिस्सा इस्तेमाल करना मुश्किल हो गया है।",
            "बारिश का पानी निकल नहीं रहा है और सड़क पर लगातार जमा है।",
            "गहरे जलभराव के कारण दोपहिया वाहन चालकों के लिए रास्ता जोखिम भरा है।",
        ],
        "hinglish": [
            "baarish ke baad road par waterlogging ho gayi hai aur traffic affect ho raha hai.",
            "road par kaafi paani jama hai aur pedestrians ke liye chalna difficult hai.",
            "paani road par jama hone ki wajah se drivers ko problem ho rahi hai.",
            "continuous waterlogging ki wajah se traffic movement slow ho gaya hai.",
            "road ka paani shops aur nearby areas tak pahunch raha hai.",
            "waterlogging ki wajah se road ka ek part use karna difficult hai.",
            "rain water drain nahi ho raha aur road par continuously jama hai.",
            "deep waterlogging ki wajah se two-wheeler riders ke liye route risky hai.",
        ],
        "en": [
            "Rainwater has accumulated on the road and traffic movement is affected.",
            "Heavy waterlogging on the road is making it difficult for pedestrians to pass.",
            "Standing water on the road is causing problems for drivers.",
            "Continuous waterlogging has slowed traffic movement on the route.",
            "Accumulated road water is reaching nearby shops and surrounding areas.",
            "Waterlogging has made part of the road difficult to use.",
            "Rainwater is not draining properly and remains on the road.",
            "Deep waterlogging is making the route risky for two-wheeler riders.",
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
        ],
    },

    "other_civic_issue": {
        "hi": [
            "सड़क किनारे स्ट्रीट लाइट खराब है और रात में क्षेत्र अंधेरा रहता है।",
            "नाली जाम होने के कारण गंदा पानी सड़क पर फैल रहा है।",
            "कूड़ा नियमित रूप से नहीं उठाया जा रहा है और आसपास गंदगी जमा है।",
            "फुटपाथ का हिस्सा टूट गया है और पैदल चलने वालों को परेशानी हो रही है।",
            "सीवर लाइन से पानी बाहर आ रहा है और आसपास बदबू फैल रही है।",
            "सार्वजनिक स्थान पर कचरा जमा होने से लोगों को परेशानी हो रही है।",
            "सड़क किनारे का फुटपाथ क्षतिग्रस्त है और चलना मुश्किल है।",
            "खराब स्ट्रीट लाइट के कारण रात में सड़क पर दृश्यता कम हो जाती है।",
            "जाम नाली के कारण बारिश का पानी ठीक से निकल नहीं पा रहा है।",
            "क्षतिग्रस्त फुटपाथ के कारण बुजुर्गों और बच्चों को चलने में दिक्कत होती है।",
        ],
        "hinglish": [
            "roadside street light kharab hai aur raat mein area dark rehta hai.",
            "drain block hone ki wajah se dirty water road par spread ho raha hai.",
            "garbage regular collect nahi ho raha aur area mein kachra jama hai.",
            "footpath ka ek part toot gaya hai aur pedestrians ko problem ho rahi hai.",
            "sewer line se paani bahar aa raha hai aur bad smell spread ho rahi hai.",
            "public place par garbage jama hai aur residents ko problem ho rahi hai.",
            "roadside footpath damaged hai aur walk karna difficult ho raha hai.",
            "street light kharab hone ki wajah se raat mein visibility low hai.",
            "blocked drain ki wajah se rain water properly drain nahi ho raha.",
            "damaged footpath ki wajah se elderly aur children ko dikkat hoti hai.",
        ],
        "en": [
            "A streetlight near the road is not working, leaving the area dark at night.",
            "A blocked drain is causing dirty water to spread onto the road.",
            "Garbage is not being collected regularly and waste is accumulating in the area.",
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


def label_for(category, text):
    text_lower = text.lower()

    if category == "open_damaged_manhole":
        if any(x in text_lower for x in ["serious", "dangerous", "risk", "hazard", "गंभीर", "खतरा"]):
            return "critical", "life_safety"
        return "high", "public_safety"

    if category == "damaged_missing_road_sign":
        if any(x in text_lower for x in ["accident", "दुर्घटना", "risk", "खतरा"]):
            return "high", "public_safety"
        return "medium", "traffic_disruption"

    if category == "road_waterlogging":
        if any(x in text_lower for x in ["deep", "गहरे", "risk", "जोखिम"]):
            return "high", "public_safety"
        return "medium", "traffic_disruption"

    # other civic issues
    if any(x in text_lower for x in ["bad smell", "dirty water", "सीवर", "गंदा पानी", "दुर्गंध"]):
        return "medium", "public_safety"

    if any(x in text_lower for x in ["streetlight", "street light", "dark", "अंधेरा", "दृश्यता", "visibility"]):
        return "medium", "public_safety"

    if any(x in text_lower for x in ["garbage", "कचरा", "waste"]):
        return "low", "none"

    if any(x in text_lower for x in ["footpath", "फुटपाथ"]):
        return "medium", "public_safety"

    if any(x in text_lower for x in ["drain", "नाली"]):
        return "medium", "property_damage"

    return "low", "none"


def append_context(text, language, context):
    location, road, landmark = context

    mode = random.choice(["location", "road", "landmark"])

    if mode == "location":
        if language == "hi":
            suffix = f" यह समस्या {location} में देखी गई है।"
        elif language == "hinglish":
            suffix = f" Ye problem {location} mein report hui hai."
        elif language == "en":
            suffix = f" The issue was reported in {location}."
        else:
            suffix = f" Ye issue {location} mein report hua hai."

        return (
            text + suffix,
            {"location": [location], "road": [], "landmark": []},
        )

    if mode == "road":
        if language == "hi":
            suffix = f" समस्या {road} पर दर्ज की गई है।"
        elif language == "hinglish":
            suffix = f" Ye issue {road} par report hua hai."
        elif language == "en":
            suffix = f" The issue was reported along {road}."
        else:
            suffix = f" Problem {road} par report hui hai."

        return (
            text + suffix,
            {"location": [], "road": [road], "landmark": []},
        )

    if language == "hi":
        suffix = f" यह समस्या {landmark} के पास है।"
    elif language == "hinglish":
        suffix = f" Ye issue {landmark} ke paas hai."
    elif language == "en":
        suffix = f" The issue was noticed near {landmark}."
    else:
        suffix = f" Ye problem {landmark} ke nearby hai."

    return (
        text + suffix,
        {"location": [], "road": [], "landmark": [landmark]},
    )


def main():
    records = []
    seen = set()

    target_per_category = 250

    for category, language_templates in TEMPLATES.items():
        candidates = []

        for language in LANGUAGES:
            for text in language_templates[language]:
                for context in CONTEXTS:
                    for _ in range(3):
                        full_text, entities = append_context(
                            text,
                            language,
                            context,
                        )

                        severity, risk = label_for(
                            category,
                            full_text,
                        )

                        key = full_text.strip().lower()

                        if key in seen:
                            continue

                        seen.add(key)

                        candidates.append({
                            "text": full_text,
                            "language": language,
                            "category": category,
                            "severity": severity,
                            "risk": risk,
                            "entities": entities,
                        })

        random.shuffle(candidates)
        candidates = candidates[:target_per_category]

        for item in candidates:
            records.append(item)

        print(
            f"{category}: {len(candidates)} unique records"
        )

    random.shuffle(records)

    output = []

    for index, record in enumerate(records, start=1):
        output.append({
            "id": f"cvki_v3_{index:05d}",
            **record,
        })

    with OUTPUT_PATH.open(
        "w",
        encoding="utf-8",
    ) as f:
        for record in output:
            f.write(
                json.dumps(
                    record,
                    ensure_ascii=False,
                )
                + "\n"
            )

    print("\n--- CVKI Training Dataset V3 Generator ---")
    print(f"Generated records : {len(output)}")
    print(f"Output             : {OUTPUT_PATH}")

    unique_texts = len(
        {record["text"] for record in output}
    )

    print(f"Unique texts       : {unique_texts}")
    print("Generation completed.")


if __name__ == "__main__":
    main()