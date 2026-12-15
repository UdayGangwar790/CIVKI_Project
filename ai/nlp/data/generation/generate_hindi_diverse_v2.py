from pathlib import Path
import json
import random


DATA_DIR = Path(__file__).resolve().parent.parent
INPUT_PATH = DATA_DIR / "dataset_cvki_final_4000.jsonl"
OUTPUT_PATH = DATA_DIR / "dataset_cvki_hindi_v2.jsonl"

SEED = 42
random.seed(SEED)


# ---------------------------------------------------------
# Contexts
# ---------------------------------------------------------

CONTEXTS = [
    ("location", "Ghaziabad"),
    ("location", "Noida"),
    ("location", "Meerut"),
    ("location", "Bareilly"),
    ("location", "Lucknow"),
    ("location", "Mathura"),
    ("location", "Agra"),
    ("location", "Kanpur"),
    ("location", "Delhi"),
    ("location", "Gurugram"),

    ("road", "MG Road"),
    ("road", "GT Road"),
    ("road", "NH-58"),
    ("road", "Kanpur Road"),
    ("road", "Mall Road"),
    ("road", "Ring Road"),
    ("road", "Dadri Road"),
    ("road", "Hapur Road"),
    ("road", "Meerut Bypass"),
    ("road", "Shaheed Path"),

    ("landmark", "Kashmere Gate"),
    ("landmark", "Varanasi Junction"),
    ("landmark", "Aligarh Junction"),
    ("landmark", "Lucknow Airport"),
    ("landmark", "Kanpur Central"),
    ("landmark", "Prayagraj Junction"),
    ("landmark", "Modinagar Railway Station"),
    ("landmark", "Ghaziabad Railway Station"),
]


# ---------------------------------------------------------
# Diverse Hindi complaint bodies
# ---------------------------------------------------------

TEMPLATES = {

    "open_damaged_manhole": [
        "सड़क पर मैनहोल का ढक्कन टूटा हुआ है और लोगों के लिए खतरा बना हुआ है।",
        "यहां खुला मैनहोल होने से पैदल चलने वालों के गिरने का जोखिम है।",
        "मैनहोल का कवर गायब है, जिससे सड़क पर चलना सुरक्षित नहीं है।",
        "सड़क के बीच खुला मैनहोल दिखाई दे रहा है और दुर्घटना की आशंका है।",
        "मैनहोल क्षतिग्रस्त होने के कारण इस हिस्से में आवागमन खतरनाक हो गया है।",
        "कई दिनों से मैनहोल खुला पड़ा है लेकिन अभी तक इसकी मरम्मत नहीं हुई है।",
        "टूटा हुआ मैनहोल रात के समय दिखाई नहीं देता और गंभीर हादसा हो सकता है।",
        "मैनहोल का ढक्कन अपनी जगह से हट गया है और राहगीरों के लिए परेशानी पैदा कर रहा है।",
        "सड़क पर खुला मैनहोल है जिसे तुरंत ढकने की जरूरत है।",
        "इस जगह पर मैनहोल की स्थिति खराब है और वाहन चालकों को भी खतरा है।",
        "खुले मैनहोल के कारण बच्चों और बुजुर्गों के लिए सड़क पार करना मुश्किल हो रहा है।",
        "मैनहोल का टूटा कवर सड़क की सुरक्षा को प्रभावित कर रहा है।",
        "सड़क पर मैनहोल खुला छोड़ दिया गया है और कोई सुरक्षा अवरोध भी नहीं है।",
        "मैनहोल क्षतिग्रस्त है और इसके आसपास से गुजरना जोखिम भरा हो गया है।",
        "बारिश के बाद खुला मैनहोल और भी खतरनाक हो गया है।",
    ],

    "damaged_missing_road_sign": [
        "सड़क का ट्रैफिक साइन टूट गया है और वाहन चालकों को सही दिशा समझने में परेशानी हो रही है।",
        "यहां चेतावनी बोर्ड क्षतिग्रस्त है और रात में दिखाई भी नहीं देता।",
        "दिशा बताने वाला रोड साइन गायब है, जिससे चालक भ्रमित हो रहे हैं।",
        "सड़क किनारे लगा संकेत बोर्ड गिर गया है और उसे दोबारा लगाने की जरूरत है।",
        "क्षतिग्रस्त साइन के कारण इस रास्ते पर यातायात संबंधी जानकारी स्पष्ट नहीं मिल रही है।",
        "रोड साइन टूटने के बाद वाहन चालकों के लिए सही मार्ग पहचानना मुश्किल हो गया है।",
        "इस सड़क पर लगा चेतावनी संकेत खराब हालत में है और दुर्घटना का जोखिम बढ़ रहा है।",
        "दिशा संबंधी बोर्ड दिखाई नहीं दे रहा है, जिससे बाहर से आने वाले चालक परेशान हैं।",
        "सड़क का संकेत बोर्ड क्षतिग्रस्त होकर नीचे गिर गया है।",
        "यहां जरूरी ट्रैफिक साइन मौजूद नहीं है और मार्गदर्शन की समस्या हो रही है।",
        "टूटा हुआ रोड साइन रात में चालकों के लिए खास परेशानी पैदा कर रहा है।",
        "सड़क पर लगा संकेत बोर्ड इतना खराब है कि उस पर लिखा संदेश पढ़ना मुश्किल है।",
        "चेतावनी साइन हट जाने से इस हिस्से में वाहन चलाना अधिक जोखिमपूर्ण हो गया है।",
        "रोड साइन की मरम्मत या उसे बदलने की आवश्यकता है।",
        "गायब दिशा संकेत के कारण यात्रियों को बार-बार रास्ता पूछना पड़ रहा है।",
    ],

    "road_waterlogging": [
        "बारिश के बाद सड़क पर काफी पानी जमा हो गया है और यातायात प्रभावित है।",
        "सड़क पर जलभराव होने से पैदल यात्रियों को आने-जाने में परेशानी हो रही है।",
        "कई घंटों से पानी सड़क पर जमा है और सामान्य आवागमन बाधित हो रहा है।",
        "इस हिस्से में पानी निकलने की व्यवस्था ठीक नहीं है, जिसके कारण सड़क जलमग्न हो गई है।",
        "भारी बारिश के बाद सड़क पर इतना पानी भर गया है कि वाहन धीरे चल रहे हैं।",
        "जलभराव के कारण सड़क का एक हिस्सा इस्तेमाल करना मुश्किल हो गया है।",
        "सड़क पर जमा पानी आसपास की दुकानों और रास्तों तक पहुंच रहा है।",
        "बारिश का पानी जमा रहने से दोपहिया वाहन चालकों को विशेष परेशानी हो रही है।",
        "लगातार पानी भरा होने के कारण इस सड़क पर यातायात की गति कम हो गई है।",
        "सड़क से पानी नहीं निकल रहा है और राहगीरों को वैकल्पिक रास्ता लेना पड़ रहा है।",
        "जलभराव इतना अधिक है कि पैदल सड़क पार करना मुश्किल हो गया है।",
        "पानी जमा होने से सड़क की हालत खराब हो गई है और वाहन फिसलने का खतरा है।",
        "नाली से पानी की निकासी नहीं होने के कारण सड़क पर जलभराव बना हुआ है।",
        "बारिश रुकने के बाद भी सड़क पर पानी जमा है और आवागमन सामान्य नहीं हुआ है।",
        "इस मार्ग पर जलभराव के कारण स्थानीय लोगों को रोज आने-जाने में परेशानी हो रही है।",
    ],

    "other_civic_issue": [
        "सड़क किनारे की स्ट्रीट लाइट खराब है और रात में यह हिस्सा अंधेरे में रहता है।",
        "नाली जाम होने के कारण गंदा पानी सड़क पर फैल रहा है।",
        "सार्वजनिक स्थान पर कूड़ा जमा है और नियमित सफाई नहीं हो रही है।",
        "फुटपाथ क्षतिग्रस्त होने के कारण पैदल चलना मुश्किल हो गया है।",
        "सड़क किनारे कचरा कई दिनों से पड़ा है और बदबू की समस्या हो रही है।",
        "स्ट्रीट लाइट बंद होने से रात में राहगीरों को दिखाई देने में परेशानी होती है।",
        "नाली की सफाई नहीं होने से पानी जमा हो रहा है और आसपास गंदगी फैल रही है।",
        "क्षतिग्रस्त फुटपाथ के कारण बुजुर्गों और बच्चों को चलने में दिक्कत होती है।",
        "कूड़ा समय पर नहीं उठाया जा रहा है, जिससे इलाके में गंदगी बढ़ रही है।",
        "सड़क के किनारे की सफाई खराब है और लोगों को रोज परेशानी का सामना करना पड़ रहा है।",
        "नाली का पानी सड़क पर आने से पैदल यात्रियों को रास्ता बदलना पड़ रहा है।",
        "रात के समय खराब स्ट्रीट लाइट के कारण इस इलाके में दृश्यता बहुत कम रहती है।",
        "फुटपाथ पर गड्ढे और टूटे हिस्से होने से पैदल चलना असुविधाजनक है।",
        "सार्वजनिक जगह पर कचरा जमा होने से आसपास का वातावरण खराब हो रहा है।",
        "इस क्षेत्र में नागरिक सुविधा की समस्या लंबे समय से बनी हुई है और ध्यान देने की जरूरत है।",
    ],
}


# ---------------------------------------------------------
# Natural context endings
# ---------------------------------------------------------

LOCATION_ENDINGS = [
    "यह समस्या {context} में देखी गई है।",
    "{context} में यह परेशानी सामने आई है।",
    "स्थानीय लोगों के अनुसार यह समस्या {context} में है।",
    "यह शिकायत {context} क्षेत्र से मिली है।",
    "{context} में इस समस्या के कारण लोगों को परेशानी हो रही है।",
]

ROAD_ENDINGS = [
    "यह समस्या {context} पर देखी गई है।",
    "{context} पर यह परेशानी सामने आई है।",
    "यह शिकायत {context} से मिली है।",
    "{context} पर आवागमन प्रभावित हो रहा है।",
    "स्थानीय लोगों ने {context} पर इस समस्या की शिकायत की है।",
]

LANDMARK_ENDINGS = [
    "यह समस्या {context} के पास देखी गई है।",
    "{context} के आसपास यह परेशानी सामने आई है।",
    "यह शिकायत {context} के आसपास से मिली है।",
    "{context} के पास लोगों को इस समस्या का सामना करना पड़ रहा है।",
    "स्थानीय लोगों ने {context} के पास इस समस्या की जानकारी दी है।",
]


PREFIXES = [
    "",
    "कृपया इस समस्या पर ध्यान दें। ",
    "कृपया जल्द कार्रवाई की जाए। ",
    "इस समस्या का जल्द समाधान किया जाना चाहिए। ",
    "स्थानीय लोगों ने इस समस्या पर कार्रवाई की मांग की है। ",
]


def choose_context(category: str):
    """
    Context selection is balanced across location/road/landmark.
    """

    return random.choice(CONTEXTS)


def build_sentence(category: str, context_type: str, context: str):
    body = random.choice(TEMPLATES[category])
    prefix = random.choice(PREFIXES)

    if context_type == "location":
        ending = random.choice(LOCATION_ENDINGS)

    elif context_type == "road":
        ending = random.choice(ROAD_ENDINGS)

    else:
        ending = random.choice(LANDMARK_ENDINGS)

    ending = ending.format(context=context)

    # Different natural sentence structures
    style = random.randint(1, 4)

    if style == 1:
        return prefix + body + " " + ending

    if style == 2:
        return ending + " " + body

    if style == 3:
        return prefix + ending + " " + body

    return body + " " + ending


def classify_severity_risk(category: str, text: str):
    if category == "open_damaged_manhole":
        if any(
            word in text
            for word in [
                "गंभीर",
                "हादसा",
                "खतरा",
                "जोखिम",
                "गिरने",
            ]
        ):
            return "critical", "life_safety"

        return "high", "public_safety"

    if category == "damaged_missing_road_sign":
        if any(
            word in text
            for word in [
                "दुर्घटना",
                "जोखिम",
                "खतरनाक",
            ]
        ):
            return "high", "public_safety"

        return "medium", "traffic_disruption"

    if category == "road_waterlogging":
        if any(
            word in text
            for word in [
                "फिसलने",
                "खतरा",
                "जोखिम",
            ]
        ):
            return "high", "public_safety"

        return "medium", "traffic_disruption"

    # other civic
    if any(
        word in text
        for word in [
            "खतरा",
            "जोखिम",
        ]
    ):
        return "medium", "public_safety"

    return "low", "none"


def make_record(old_record, index):
    category = old_record["category"]

    context_type, context = choose_context(category)

    text = build_sentence(
        category,
        context_type,
        context,
    )

    severity, risk = classify_severity_risk(
        category,
        text,
    )

    entities = {
        "location": [],
        "road": [],
        "landmark": [],
    }

    entities[context_type].append(context)

    return {
        "id": f"cvki_hindi_v2_{index:04d}",
        "text": text,
        "language": "hi",
        "category": category,
        "severity": severity,
        "risk": risk,
        "entities": entities,
    }


def main():
    with INPUT_PATH.open("r", encoding="utf-8") as f:
        records = [
            json.loads(line)
            for line in f
            if line.strip()
        ]

    hindi_records = [
        r for r in records
        if r["language"] == "hi"
    ]

    if len(hindi_records) != 1000:
        raise RuntimeError(
            f"Expected 1000 Hindi records, "
            f"found {len(hindi_records)}"
        )

    # Preserve exact category balance.
    categories = [
        "open_damaged_manhole",
        "damaged_missing_road_sign",
        "road_waterlogging",
        "other_civic_issue",
    ]

    output = []
    used_texts = set()

    for category in categories:
        source = [
            r for r in hindi_records
            if r["category"] == category
        ]

        if len(source) != 250:
            raise RuntimeError(
                f"{category}: expected 250, "
                f"found {len(source)}"
            )

        count = 0

        while count < 250:
            candidate = make_record(
                source[count],
                len(output) + 1,
            )

            if candidate["text"] in used_texts:
                continue

            used_texts.add(candidate["text"])
            output.append(candidate)
            count += 1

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

    print("--- CVKI Hindi Diversity V2 Generator ---")
    print()
    print(f"Input Hindi records : {len(hindi_records)}")
    print(f"Output records      : {len(output)}")
    print(f"Unique texts        : {len(used_texts)}")
    print(f"Output              : {OUTPUT_PATH}")

    print()
    print("Category distribution:")

    counts = {}

    for record in output:
        counts[record["category"]] = (
            counts.get(record["category"], 0) + 1
        )

    for category, count in sorted(counts.items()):
        print(f"{category}: {count}")

    print()
    print("Generation completed.")


if __name__ == "__main__":
    main()