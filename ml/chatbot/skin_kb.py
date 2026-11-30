"""Ayurvedic knowledge base for skin conditions (DRAFT: every entry must be checked by a Vaidya before release).

Keyed by the 23 DermNet classes the image model predicts. For each: plain name, classical correlate (Kushtha /
Kshudra roga), doshas involved, internal herbs and classical formulations with the usual adult dose range (as given
in Ayurvedic formularies; to be individualised by a Vaidya), external applications, diet, lifestyle, procedures,
when a doctor is needed, and references (chapter level).

General principles (Charaka Samhita Chikitsa Sthana 7, Kushtha Chikitsa):
  * Kushtha always involves all three doshas with Rakta, Mamsa, Twak and Lasika; treatment follows the dominant dosha:
    Vata - ghee-based medicines; Pitta - purgation (virechana), bloodletting, bitter and cooling herbs; Kapha - emesis
    (vamana), drying and pungent applications.
  * Causes include viruddha ahara (incompatible foods such as milk with fish or sour fruit), excess sour, salty,
    fermented and heavy food, curd at night, day sleep after meals, suppressing natural urges, and exertion or
    bathing in cold water just after heat or meals.
  * Khadira (Acacia catechu) is the foremost herb for Kushtha (Charaka Sutra Sthana 25: khadirah kushthaghnanam).
"""

GENERAL = {
    "principles": "In Ayurveda most skin diseases come under Kushtha (18 types: 7 major, 11 minor) and Kshudra roga. All "
                  "three doshas are involved together with Rakta (blood), Mamsa (muscle), Twak (skin) and Lasika "
                  "(lymph). Treatment = removing causes (nidana parivarjana), cleansing (shodhana: vamana, virechana, "
                  "raktamokshana under a Vaidya), pacifying medicines (shamana, mainly bitter tikta herbs), external "
                  "applications (lepa, taila) and rejuvenation (rasayana).",
    "avoid": "Viruddha ahara (milk with fish, sour fruit or salt; curd at night), excess sour, salty, fermented, fried "
             "and heavy food, new grains, jaggery and sesame in excess, alcohol; day sleep after meals; suppressing "
             "urges; cold baths right after exertion or meals.",
    "favour": "Old rice, wheat, barley (yava), moong dal, bitter vegetables (karela, parwal/patola, neem flowers), "
              "light warm freshly cooked food, ghee in small amounts (more for dry Vata types), warm water.",
    "single_herbs": "Usual adult doses of single-herb powders (churna), Ayurvedic Pharmacopoeia of India ranges, taken "
                    "with water after meals: Haridra (turmeric) 1-3 g; Nimba (neem) leaf powder 1-3 g; Manjishtha "
                    "1-3 g; Khadira 1-3 g; Guduchi 3-6 g (or Guduchi satva 1-2 g); Amalaki 3-6 g; Yashtimadhu 2-4 g; "
                    "Sariva 3-6 g; Bakuchi 1-3 g (seeds are strong: only under a Vaidya). Decoction (kwath) 15-30 ml "
                    "twice daily. Children, pregnancy and breastfeeding: only on a Vaidya's advice.",
    "refs": "Charaka Samhita Chikitsa Sthana 7 (Kushtha); Sushruta Samhita Nidana 5 and Chikitsa 9-10; Ashtanga Hridaya "
            "Nidana 14 and Chikitsa 19-20; Sushruta Nidana 13 and Chikitsa 20 (Kshudra roga); Madhava Nidana 49-50.",
}

# urgency: "routine" | "see_doctor" (should be examined) | "urgent" (possible cancer or serious systemic disease)
SKIN = {
    "Acne and Rosacea Photos": {
        "name": {"en": "Acne / rosacea", "hi": "मुंहासे / रोसेशिया", "hl": "Muhase (acne) / rosacea"},
        "ayurveda": "Yuvan Pidika or Mukhadushika (acne: Kapha-Vata with Rakta; Sushruta Nidana 13); rosacea is closer "
                    "to a Pitta-Rakta condition.",
        "doshas": "Kapha, Vata, Rakta (Pitta in rosacea)",
        "internal": [
            "Manjishtha (Rubia cordifolia), Nimba (neem), Haridra (turmeric), Sariva (Hemidesmus), Khadira",
            "Mahamanjishthadi kwath 15-20 ml with equal water twice daily before meals",
            "Kaishore guggulu 500 mg twice daily after meals",
            "Arogyavardhini vati 250 mg twice daily (contains processed minerals: only under a Vaidya)",
        ],
        "external": [
            "Lepa of Lodhra, Vacha and Dhanyaka (coriander) ground in water, on the spots for 15-20 minutes "
            "(Sushruta Chikitsa 20 for Mukhadushika)",
            "Fresh neem leaf paste with a pinch of turmeric",
            "Raktachandana (red sandalwood) paste for redness; Kumkumadi taila at night for marks (not on active pimples)",
        ],
        "diet": "Cut fried, oily, very spicy and sour food, excess sweets, bakery and fast food; favour bitter "
                "vegetables, fruits, enough water.",
        "lifestyle": "Wash the face twice a day, do not squeeze pimples, sleep on time, avoid day sleep, manage stress.",
        "procedures": "For stubborn acne a Vaidya may advise virechana or local raktamokshana (jalaukavacharana, leech "
                      "therapy).",
        "doctor": "see a doctor for painful nodules or cysts, scarring, or acne with irregular periods or excess hair.",
        "urgency": "routine",
        "refs": "Sushruta Nidana 13 and Chikitsa 20; Ashtanga Hridaya Uttara 31-32.",
    },
    "Actinic Keratosis Basal Cell Carcinoma and other Malignant Lesions": {
        "name": {"en": "Actinic keratosis / possible skin cancer (basal cell, squamous cell)",
                 "hi": "एक्टिनिक केराटोसिस / संभावित त्वचा कैंसर", "hl": "Actinic keratosis / sambhavit skin cancer"},
        "ayurveda": "Arbuda (growth) of the skin; Kapha-Meda with Rakta and Mamsa (Sushruta Nidana 11).",
        "doshas": "Kapha, Rakta, Mamsa",
        "internal": [
            "Only alongside cancer treatment, as supportive rasayana: Guduchi, Amalaki, Haridra, Kanchanara guggulu "
            "500 mg twice daily (classically used for Granthi and Arbuda)",
        ],
        "external": ["No herbal application should be used on a suspected skin cancer before a biopsy."],
        "diet": "Light, fresh, balanced food; avoid alcohol and smoking.",
        "lifestyle": "Strict sun protection (shade, hat, full sleeves), especially 10 am to 4 pm.",
        "procedures": "Treatment is surgical or dermatological; Ayurveda is supportive only.",
        "doctor": "see a dermatologist soon for examination and biopsy: these lesions can be or become cancer.",
        "urgency": "urgent",
        "refs": "Sushruta Nidana 11 and Chikitsa 18 (Granthi, Arbuda).",
    },
    "Atopic Dermatitis Photos": {
        "name": {"en": "Atopic dermatitis (eczema)", "hi": "एटोपिक डर्मेटाइटिस (एक्ज़िमा)",
                 "hl": "Atopic dermatitis (eczema)"},
        "ayurveda": "Vicharchika (Kapha-pradhana kshudra kushtha: itching, oozing, dark discolouration; Charaka "
                    "Chikitsa 7); the dry, cracked form is Vata-Kapha.",
        "doshas": "Kapha, Pitta, Vata (dry type)",
        "internal": [
            "Khadira, Nimba, Manjishtha, Guduchi, Haridra",
            "Panchatikta ghrita guggulu 500 mg twice daily after meals",
            "Mahatiktaka ghrita 1-2 teaspoons (6-12 g) with warm water on an empty stomach (dry, cracked eczema)",
            "Khadirarishta 15-20 ml with equal water after meals",
            "Haridra khanda 3-5 g twice daily with warm milk or water (itching)",
        ],
        "external": [
            "Jatyadi taila or Marichyadi taila on dry, cracked patches",
            "Virgin coconut oil or Shatadhauta ghrita on raw, burning skin",
            "Wash with lukewarm decoction of neem leaves",
        ],
        "diet": "Avoid curd (especially at night), fish with milk, very sour, salty, fermented and fried food; favour "
                "moong dal, old rice, bitter vegetables, ghee in moderation.",
        "lifestyle": "Lukewarm (not hot) baths, mild soap-free cleansers, moisturise right after bathing, cotton "
                     "clothes, keep nails short, avoid known triggers.",
        "procedures": "Classically virechana (purgation) and, for thick patches, raktamokshana by a Vaidya.",
        "doctor": "see a doctor if it is weeping with pus or fever, spreading fast, or in a baby.",
        "urgency": "routine",
        "refs": "Charaka Chikitsa 7; Ashtanga Hridaya Chikitsa 19.",
    },
    "Bullous Disease Photos": {
        "name": {"en": "Blistering (bullous) disease, e.g. pemphigus or pemphigoid",
                 "hi": "फफोले वाली बीमारी (पेम्फिगस आदि)", "hl": "Phaphole wali bimari (pemphigus waghera)"},
        "ayurveda": "Visphota (blisters; Pitta-Rakta, Sushruta Nidana 13 and Madhava Nidana 53).",
        "doshas": "Pitta, Rakta",
        "internal": [
            "Supportive, with dermatology care: Guduchi, Chandana, Usheera, Sariva, Yashtimadhu",
            "Kamadudha rasa 250 mg twice daily (contains minerals: only under a Vaidya)",
        ],
        "external": ["Shatadhauta ghrita on raw areas; Chandana and Usheera paste for burning"],
        "diet": "Cooling, bland, soft food; avoid spicy, sour, salty, fermented food and alcohol.",
        "lifestyle": "Do not burst blisters; keep areas clean; loose cotton clothing.",
        "procedures": "Hospital or dermatology treatment comes first.",
        "doctor": "see a dermatologist promptly: widespread or mouth blisters can be serious.",
        "urgency": "urgent",
        "refs": "Sushruta Nidana 13; Madhava Nidana 53 (Visphota).",
    },
    "Cellulitis Impetigo and other Bacterial Infections": {
        "name": {"en": "Bacterial skin infection (impetigo, cellulitis, boils)",
                 "hi": "बैक्टीरियल त्वचा संक्रमण (इम्पेटिगो, सेल्युलाइटिस, फोड़े)",
                 "hl": "Bacterial skin infection (impetigo, cellulitis, phode)"},
        "ayurveda": "Visarpa (spreading inflammation such as cellulitis; Charaka Chikitsa 21) and Pidika / Vidradhi "
                    "(boils, abscess); Pitta-Rakta.",
        "doshas": "Pitta, Rakta, Kapha",
        "internal": [
            "Nimba, Guduchi, Manjishtha, Patola, Kiratatikta (chirayata)",
            "Gandhaka rasayana 250-500 mg twice daily",
            "Kaishore guggulu 500 mg twice daily",
        ],
        "external": [
            "Wash with lukewarm decoction of neem leaves or Triphala",
            "Jatyadi taila on small healing sores; Chandana paste for burning",
        ],
        "diet": "Light, cooling food; avoid spicy, sour, fermented and fried food.",
        "lifestyle": "Keep the area clean and dry, do not share towels, cut nails, wash hands.",
        "procedures": "Classical Visarpa treatment includes virechana and raktamokshana under a Vaidya.",
        "doctor": "spreading redness, fever, red streaks or a painful swelling need a doctor the same day "
                  "(antibiotics may be needed).",
        "urgency": "see_doctor",
        "refs": "Charaka Chikitsa 21 (Visarpa); Sushruta Nidana 9 (Vidradhi).",
    },
    "Eczema Photos": {
        "name": {"en": "Eczema (dermatitis)", "hi": "एक्ज़िमा (खुजली वाला चर्म रोग)", "hl": "Eczema (khujli wala charm rog)"},
        "ayurveda": "Vicharchika (Kapha-pradhana: itching, oozing, dark patches); on palms and soles with cracks it "
                    "is Vipadika (Vata-Kapha) (Charaka Chikitsa 7).",
        "doshas": "Kapha, Pitta, Vata",
        "internal": [
            "Khadira, Nimba, Manjishtha, Guduchi, Haridra",
            "Panchatikta ghrita guggulu 500 mg twice daily after meals",
            "Khadirarishta 15-20 ml with equal water after meals",
            "Mahatiktaka ghrita 6-12 g on an empty stomach for dry, cracked eczema",
        ],
        "external": [
            "Jatyadi taila or Marichyadi taila; for cracked palms/soles (Vipadika) Sarjarasa malahara",
            "Neem leaf decoction wash; coconut oil to moisturise",
        ],
        "diet": "Avoid curd, fish with milk, sour, salty, fermented and fried food; favour moong, old rice, bitter "
                "vegetables.",
        "lifestyle": "Avoid soaps and detergents on the skin (wear gloves), moisturise, cotton clothing, lukewarm water.",
        "procedures": "Virechana is the main cleansing therapy for chronic eczema (by a Vaidya).",
        "doctor": "see a doctor for oozing with pus, fever, or eczema that spreads quickly.",
        "urgency": "routine",
        "refs": "Charaka Chikitsa 7; Sushruta Nidana 5.",
    },
    "Exanthems and Drug Eruptions": {
        "name": {"en": "Rash from a viral illness or a medicine (drug eruption)",
                 "hi": "वायरल बुखार या दवा से होने वाले दाने", "hl": "Viral ya dawa se hone wale daane"},
        "ayurveda": "Visphota / Masurika-like eruptions and Sheetapitta (Pitta-Kapha with Rakta).",
        "doshas": "Pitta, Rakta, Kapha",
        "internal": ["Guduchi, Nimba, Chandana, Sariva, Yashtimadhu",
                     "Guduchi satva 500 mg twice daily; Sutashekhar rasa 125-250 mg twice daily (under a Vaidya)"],
        "external": ["Chandana and Usheera paste or calamine-like cooling paste; Shatadhauta ghrita on raw skin"],
        "diet": "Light, cooling, easily digested food; plenty of fluids.",
        "lifestyle": "Rest; note any new medicine taken in the last 6 weeks.",
        "procedures": "None until a doctor has excluded a drug reaction.",
        "doctor": "if it started after a new medicine, stop and see a doctor the same day; blisters, peeling, mouth "
                  "sores or fever are an emergency (call 112).",
        "urgency": "see_doctor",
        "refs": "Madhava Nidana 50 (Sheetapitta) and 53 (Visphota).",
    },
    "Hair Loss Photos Alopecia and other Hair Diseases": {
        "name": {"en": "Hair loss (alopecia) and scalp disease", "hi": "बाल झड़ना (एलोपेसिया)", "hl": "Baal jhadna (alopecia)"},
        "ayurveda": "Indralupta / Khalitya (Pitta with Vata in the hair roots, Kapha and Rakta blocking regrowth; "
                    "Sushruta Nidana 13); dandruff is Darunaka (Kapha-Vata).",
        "doshas": "Pitta, Vata, Kapha",
        "internal": [
            "Bhringaraja, Amalaki, Yashtimadhu, Guduchi",
            "Narasimha rasayana or Chyavanaprasha 1-2 teaspoons daily",
            "Amalaki churna 3 g twice daily",
        ],
        "external": [
            "Bhringaraja taila or Nilibhringadi taila massaged into the scalp 2-3 times a week",
            "For dandruff: Durdurapatradi taila, neem oil",
            "Nasya with Anu taila 2 drops each nostril in the morning (classical for hair; under a Vaidya)",
        ],
        "diet": "Protein, iron and fresh food; avoid very spicy, salty and sour food and alcohol.",
        "lifestyle": "Gentle hair care, no tight hairstyles, regular sleep, manage stress.",
        "procedures": "For patchy alopecia a Vaidya may do pracchana (pricking) with lepa.",
        "doctor": "see a doctor for sudden heavy loss, patches with scaling, or loss with other symptoms "
                  "(thyroid, anaemia).",
        "urgency": "routine",
        "refs": "Sushruta Nidana 13 and Chikitsa 20; Ashtanga Hridaya Uttara 23-24.",
    },
    "Herpes HPV and other STDs Photos": {
        "name": {"en": "Herpes, genital warts and other sexually transmitted infections",
                 "hi": "हर्पीज़, जननांग मस्से और यौन संचारित संक्रमण", "hl": "Herpes, genital warts aur STD"},
        "ayurveda": "Visarpa (herpes; Kakshya for zoster; Charaka Chikitsa 21) and Upadamsha (genital sores; "
                    "Sushruta Nidana 12).",
        "doshas": "Pitta, Rakta",
        "internal": ["Guduchi, Nimba, Yashtimadhu, Manjishtha", "Kaishore guggulu 500 mg twice daily"],
        "external": ["Shatadhauta ghrita or Yashtimadhu ghrita on painful sores; Chandana paste"],
        "diet": "Cooling, light food; avoid spicy, sour food and alcohol.",
        "lifestyle": "Avoid sexual contact until examined; partners may need testing.",
        "procedures": "None before medical diagnosis.",
        "doctor": "see a doctor for testing and treatment (antivirals or other medicines may be needed).",
        "urgency": "see_doctor",
        "refs": "Sushruta Nidana 12 (Upadamsha); Charaka Chikitsa 21.",
    },
    "Light Diseases and Disorders of Pigmentation": {
        "name": {"en": "Pigmentation disorder (vitiligo, melasma, sun allergy)",
                 "hi": "रंग से जुड़े रोग (सफ़ेद दाग, झाइयाँ, धूप की एलर्जी)",
                 "hl": "Rang se jude rog (safed daag, jhaaiyan, dhoop ki allergy)"},
        "ayurveda": "Shvitra / Kilasa (vitiligo; Charaka Chikitsa 7.162-177) and Vyanga (melasma, Vata-Pitta; "
                    "Sushruta Nidana 13).",
        "doshas": "Vata, Pitta, Kapha (Shvitra is tridoshic; Vyanga Vata-Pitta)",
        "internal": [
            "Vitiligo: Bakuchi (Psoralea corylifolia) churna 1-3 g daily, Khadira, Guduchi, Amalaki; Khadirarishta "
            "15-20 ml after meals; Arogyavardhini vati 250 mg twice daily (under a Vaidya)",
            "Melasma: Manjishtha, Sariva, Chandana, Yashtimadhu (varnya herbs); Mahamanjishthadi kwath 15-20 ml twice daily",
        ],
        "external": [
            "Vitiligo: Bakuchi taila or Avalgujadi lepa on white patches followed by 5-10 minutes of early morning "
            "sun (photosensitising: start with a few minutes, never on normal skin)",
            "Melasma: Kumkumadi taila at night; Manjishtha and Raktachandana paste",
        ],
        "diet": "Vitiligo: avoid viruddha ahara (milk with fish, sour or salt), excess sour food; melasma: avoid "
                "spicy, sour food and alcohol.",
        "lifestyle": "Sun protection for melasma and sun allergy; regular routine and stress control.",
        "procedures": "For Shvitra, Charaka advises virechana before Bakuchi therapy (under a Vaidya).",
        "doctor": "see a doctor for rapidly spreading white patches or a rash after sun exposure with blisters.",
        "urgency": "routine",
        "refs": "Charaka Chikitsa 7.162-177 (Shvitra); Sushruta Nidana 13 and Chikitsa 20 (Vyanga).",
    },
    "Lupus and other Connective Tissue diseases": {
        "name": {"en": "Lupus or another connective-tissue (autoimmune) disease",
                 "hi": "ल्यूपस या अन्य ऑटोइम्यून त्वचा रोग", "hl": "Lupus ya doosra autoimmune rog"},
        "ayurveda": "No single correlate; features of Vatarakta and Rakta-Pitta (Charaka Chikitsa 29).",
        "doshas": "Vata, Pitta, Rakta",
        "internal": ["Supportive only, with a rheumatologist: Guduchi, Amalaki, Manjishtha; Kaishore guggulu 500 mg "
                     "twice daily"],
        "external": ["Sun protection; Chandana paste for burning rashes"],
        "diet": "Light, anti-inflammatory food; avoid spicy, sour, fermented food and alcohol.",
        "lifestyle": "Strict sun protection, rest, regular follow-up.",
        "procedures": "None without the treating doctor's agreement.",
        "doctor": "see a doctor (dermatologist or rheumatologist): these diseases can affect kidneys, joints and blood.",
        "urgency": "urgent",
        "refs": "Charaka Chikitsa 29 (Vatarakta).",
    },
    "Melanoma Skin Cancer Nevi and Moles": {
        "name": {"en": "Mole (nevus) or possible melanoma", "hi": "तिल / संभावित मेलेनोमा", "hl": "Til (mole) / sambhavit melanoma"},
        "ayurveda": "Tilakalaka / Mashaka (benign moles, Vata; Sushruta Nidana 13); a changing mole may be Arbuda.",
        "doshas": "Vata (moles); Arbuda: Kapha-Rakta",
        "internal": ["None for moles; for melanoma Ayurveda is supportive only (Guduchi, Amalaki) alongside cancer care"],
        "external": ["Do not apply caustic pastes (kshara) or herbs to a mole before a doctor has examined it."],
        "diet": "Balanced fresh food.",
        "lifestyle": "Sun protection; check moles monthly with the ABCDE rule (asymmetry, border, colour, diameter "
                     "over 6 mm, evolving).",
        "procedures": "Kshara or agni karma for benign moles only after a dermatologist has excluded melanoma.",
        "doctor": "a mole that is new, changing, bleeding, itching or irregular must be seen by a dermatologist soon.",
        "urgency": "urgent",
        "refs": "Sushruta Nidana 13 and Chikitsa 20.",
    },
    "Nail Fungus and other Nail Disease": {
        "name": {"en": "Nail fungus and other nail disease", "hi": "नाखून का फंगस और अन्य नाखून रोग",
                 "hl": "Naakhun ka fungus aur naakhun ke rog"},
        "ayurveda": "Kunakha (diseased nail) and Chippa / Upanakha (paronychia; Sushruta Nidana 13).",
        "doshas": "Kapha, Pitta, Vata",
        "internal": ["Khadira, Nimba, Haridra; Gandhaka rasayana 250-500 mg twice daily; Arogyavardhini vati 250 mg "
                     "twice daily (under a Vaidya)"],
        "external": ["Nimba taila or Karanja taila on and around the nail twice daily for months",
                     "Soak in lukewarm Triphala or neem decoction, then dry completely"],
        "diet": "Avoid excess sweets, curd and fermented food.",
        "lifestyle": "Keep feet and hands dry, change socks daily, do not share nail clippers or footwear.",
        "procedures": "None usually.",
        "doctor": "see a doctor for a painful swollen nail fold with pus, or nail changes with diabetes.",
        "urgency": "routine",
        "refs": "Sushruta Nidana 13 and Chikitsa 20.",
    },
    "Poison Ivy Photos and other Contact Dermatitis": {
        "name": {"en": "Contact dermatitis (allergic or irritant)", "hi": "कॉन्टैक्ट डर्मेटाइटिस (किसी चीज़ से एलर्जी)",
                 "hl": "Contact dermatitis (kisi cheez se allergy)"},
        "ayurveda": "Like Vicharchika with Pitta-Kapha (itching, redness, oozing) brought on by an external cause.",
        "doshas": "Pitta, Kapha",
        "internal": ["Haridra khanda 3-5 g twice daily; Nimba, Guduchi, Sariva; Kamadudha rasa 250 mg (under a Vaidya)"],
        "external": ["Chandana and Usheera paste or fresh Kumari (aloe vera) gel; Shatadhauta ghrita on raw skin",
                     "Neem decoction wash"],
        "diet": "Cooling food; avoid spicy, sour and fermented food.",
        "lifestyle": "Find and avoid the trigger (metal, cosmetics, detergent, plants, hair dye); gloves for wet work.",
        "procedures": "None usually.",
        "doctor": "see a doctor for swelling of the face or eyes, or rash with fever.",
        "urgency": "routine",
        "refs": "Charaka Chikitsa 7; Madhava Nidana 50.",
    },
    "Psoriasis pictures Lichen Planus and related diseases": {
        "name": {"en": "Psoriasis / lichen planus", "hi": "सोरायसिस / लाइकेन प्लेनस", "hl": "Psoriasis / lichen planus"},
        "ayurveda": "Ekakushtha (large, thick, fish-scale plaques - matsyashakalopama; Vata-Kapha) and Kitibha "
                    "(rough, dark, hard patches; Charaka Chikitsa 7); lichen planus is closer to Kitibha.",
        "doshas": "Vata, Kapha (Pitta when red and inflamed)",
        "internal": [
            "Guduchi, Nimba, Khadira, Patola, Aragvadha, Manjishtha",
            "Panchatikta ghrita guggulu 500 mg twice daily; Mahatiktaka ghrita 6-12 g on an empty stomach",
            "Arogyavardhini vati 250 mg twice daily; Gandhaka rasayana 250-500 mg twice daily (under a Vaidya)",
            "Khadirarishta 15-20 ml with equal water after meals",
        ],
        "external": [
            "Shwetakutaja (Wrightia tinctoria) oil, known as 777 oil / Dinesavalyadi taila, on plaques before "
            "morning sun",
            "Karanja taila or Jatyadi taila; coconut oil to soften scales",
        ],
        "diet": "Avoid viruddha ahara, sour, salty, fermented, red meat, alcohol, curd at night; favour bitter "
                "vegetables, moong, old rice, ghee for dry skin.",
        "lifestyle": "Daily moisturising, short early-morning sun, stress control (stress triggers flares), no "
                     "scratching or picking scales.",
        "procedures": "Classical treatment repeats shodhana (vamana, virechana) and takradhara for scalp; done in a "
                      "Panchakarma centre under a Vaidya.",
        "doctor": "see a doctor for widespread red skin, joint pain or fever (psoriatic arthritis, erythroderma).",
        "urgency": "routine",
        "refs": "Charaka Chikitsa 7; Ashtanga Hridaya Chikitsa 19.",
    },
    "Scabies Lyme Disease and other Infestations and Bites": {
        "name": {"en": "Scabies, insect bites and infestations", "hi": "खाज (स्केबीज़), कीड़े के काटने",
                 "hl": "Khaaj (scabies), keede ke kaatne"},
        "ayurveda": "Pama (scabies: small itchy papules, Kapha-Pitta; Charaka Chikitsa 7) and Keeta damsha (bites).",
        "doshas": "Kapha, Pitta",
        "internal": ["Gandhaka rasayana 250-500 mg twice daily; Nimba, Haridra, Khadira"],
        "external": [
            "Gandhaka (sulphur) malahara or Gandhakadi taila over the whole body from the neck down at night, for "
            "3 nights",
            "Karanja taila or neem oil; Chakramarda (Cassia tora) seed paste on itchy spots",
        ],
        "diet": "Avoid sweets, curd and heavy food while it lasts.",
        "lifestyle": "Treat everyone in the house at the same time; wash clothes and bedding in hot water and dry in "
                     "the sun; cut nails.",
        "procedures": "None.",
        "doctor": "see a doctor if it does not clear in 2 weeks, if sores have pus, or after a tick bite with fever "
                  "or a spreading ring rash (Lyme).",
        "urgency": "routine",
        "refs": "Charaka Chikitsa 7; Sushruta Kalpa 8 (bites).",
    },
    "Seborrheic Keratoses and other Benign Tumors": {
        "name": {"en": "Benign skin growth (seborrhoeic keratosis, skin tags)", "hi": "साधारण त्वचा की गांठ / उभार",
                 "hl": "Sadharan skin growth (seborrhoeic keratosis, skin tag)"},
        "ayurveda": "Charmakila (skin growth, Vyana-Vata with Kapha) and Granthi (Sushruta Nidana 13 and 11).",
        "doshas": "Vata, Kapha",
        "internal": ["Usually none needed; Kanchanara guggulu 500 mg twice daily is classically used for Granthi"],
        "external": ["Kshara (alkaline) application or agni karma (cautery) by a Vaidya, only after a doctor "
                     "confirms it is benign"],
        "diet": "Balanced food.",
        "lifestyle": "Do not pick or cut it yourself.",
        "procedures": "Kshara karma or agni karma (Sushruta Chikitsa 20) by a trained Vaidya.",
        "doctor": "have any growth that changes, bleeds or looks different from the others checked by a dermatologist.",
        "urgency": "see_doctor",
        "refs": "Sushruta Nidana 13 and Chikitsa 20.",
    },
    "Systemic Disease": {
        "name": {"en": "Skin signs of an internal disease", "hi": "अंदरूनी बीमारी के त्वचा पर लक्षण",
                 "hl": "Andaruni bimari ke skin par lakshan"},
        "ayurveda": "Depends on the underlying disease.",
        "doshas": "Depends on the underlying disease",
        "internal": ["Only with the treating doctor: rasayana such as Guduchi and Amalaki"],
        "external": ["Gentle moisturising with coconut oil"],
        "diet": "As advised for the underlying disease.",
        "lifestyle": "Regular follow-up.",
        "procedures": "None without the doctor.",
        "doctor": "see a physician: skin changes like these can come from diabetes, liver, kidney or thyroid disease.",
        "urgency": "urgent",
        "refs": "-",
    },
    "Tinea Ringworm Candidiasis and other Fungal Infections": {
        "name": {"en": "Fungal infection (ringworm / tinea, candida)", "hi": "दाद / फंगल संक्रमण", "hl": "Daad / fungal infection"},
        "ayurveda": "Dadru (raised, round, red, itchy patches with a clear border; Kapha-Pitta; Charaka Chikitsa 7).",
        "doshas": "Kapha, Pitta",
        "internal": [
            "Gandhaka rasayana 250-500 mg twice daily; Arogyavardhini vati 250 mg twice daily (under a Vaidya)",
            "Khadira, Nimba, Haridra; Khadirarishta 15-20 ml with equal water after meals",
        ],
        "external": [
            "Chakramarda (Cassia tora) seed paste with lemon juice or buttermilk (classical Dadrughna lepa) twice daily",
            "Gandhaka malahara or Karanja taila; Nimba and Haridra paste",
            "Continue for 2 weeks after the patch has gone",
        ],
        "diet": "Avoid sweets, curd, fermented and heavy food; favour light, bitter, freshly cooked food.",
        "lifestyle": "Keep folds dry, loose cotton clothes, change innerwear daily, wash towels separately, do not "
                     "share combs, towels or clothes; treat family members and pets with patches.",
        "procedures": "None usually.",
        "doctor": "see a doctor if it is widespread, on the scalp or nails, keeps coming back, or after using steroid "
                  "creams.",
        "urgency": "routine",
        "refs": "Charaka Chikitsa 7; Ashtanga Hridaya Chikitsa 19.",
    },
    "Urticaria Hives": {
        "name": {"en": "Urticaria (hives)", "hi": "पित्ती (अर्टिकेरिया)", "hl": "Pitti (urticaria)"},
        "ayurveda": "Sheetapitta / Udarda (itchy wheals like wasp stings after exposure to cold wind; Vata-Kapha "
                    "with Pitta; Madhava Nidana 50).",
        "doshas": "Kapha, Vata, Pitta",
        "internal": [
            "Haridra khanda 3-5 g twice daily with warm water or milk (the classical medicine for Sheetapitta)",
            "Guduchi, Nimba, Yashtimadhu; Sutashekhar rasa 125-250 mg twice daily (under a Vaidya)",
        ],
        "external": ["Abhyanga (oil massage) with mustard oil, then a warm bath (classical for Sheetapitta)",
                     "Neem leaf decoction bath"],
        "diet": "Avoid fish, prawns, curd, very sour food, fermented food, food colours and known triggers.",
        "lifestyle": "Avoid sudden cold wind and cold water; keep a diary of triggers.",
        "procedures": "Vamana and virechana for chronic Sheetapitta (by a Vaidya).",
        "doctor": "swelling of lips, tongue or throat, or difficulty breathing is an emergency: call 112.",
        "urgency": "routine",
        "refs": "Madhava Nidana 50; Bhaishajya Ratnavali Sheetapitta chapter.",
    },
    "Vascular Tumors": {
        "name": {"en": "Vascular growth (haemangioma, pyogenic granuloma)", "hi": "रक्त वाहिका की गांठ (हीमैंजियोमा)",
                 "hl": "Rakt vahini ki gaanth (haemangioma)"},
        "ayurveda": "Raktarbuda / Siragranthi (Sushruta Nidana 11).",
        "doshas": "Rakta, Pitta",
        "internal": ["Supportive: Kanchanara guggulu 500 mg twice daily (under a Vaidya)"],
        "external": ["Nothing caustic on a bleeding or growing lesion"],
        "diet": "Balanced food.",
        "lifestyle": "Protect from injury.",
        "procedures": "Medical or surgical treatment.",
        "doctor": "see a doctor for any growing or bleeding lesion, or one near the eye or airway in a child.",
        "urgency": "see_doctor",
        "refs": "Sushruta Nidana 11.",
    },
    "Vasculitis Photos": {
        "name": {"en": "Vasculitis (inflamed small blood vessels)", "hi": "वैस्कुलाइटिस (रक्त वाहिकाओं की सूजन)",
                 "hl": "Vasculitis (khoon ki naliyon ki soojan)"},
        "ayurveda": "Features of Vatarakta and Raktapitta (Charaka Chikitsa 29 and 4).",
        "doshas": "Vata, Pitta, Rakta",
        "internal": ["Supportive with a doctor: Guduchi, Manjishtha; Kaishore guggulu 500 mg twice daily"],
        "external": ["Cooling Chandana paste"],
        "diet": "Light, cooling food; avoid alcohol.",
        "lifestyle": "Rest, leg elevation.",
        "procedures": "None without the doctor.",
        "doctor": "see a doctor soon: vasculitis can involve kidneys and joints (blood and urine tests are needed).",
        "urgency": "urgent",
        "refs": "Charaka Chikitsa 29 and 4.",
    },
    "Warts Molluscum and other Viral Infections": {
        "name": {"en": "Warts and molluscum (viral skin growths)", "hi": "मस्से और मोलस्कम", "hl": "Masse (warts) aur molluscum"},
        "ayurveda": "Charmakila (warts; Sushruta Nidana 13) and Ajagallika-like papules (molluscum).",
        "doshas": "Vata, Kapha",
        "internal": ["Guduchi, Nimba, Haridra for immunity; Kaishore guggulu 500 mg twice daily"],
        "external": [
            "Kasisadi taila on the wart twice daily (protect surrounding skin)",
            "Kshara karma or agni karma by a Vaidya for stubborn warts (Sushruta Chikitsa 20)",
        ],
        "diet": "Light, fresh food.",
        "lifestyle": "Do not pick; do not share towels or razors; keep feet dry for plantar warts.",
        "procedures": "Kshara karma / agni karma.",
        "doctor": "see a doctor for warts on the face or genitals, or many warts.",
        "urgency": "routine",
        "refs": "Sushruta Nidana 13 and Chikitsa 20.",
    },
}

# Dosha involvement from what the person reports (classical Kushtha lakshana, Charaka Chikitsa 7.21-29).
SYMPTOMS = {
    "itching": {"label": "itching", "dosha": "K"},
    "burning": {"label": "burning or heat", "dosha": "P"},
    "pain": {"label": "pain, pricking or tearing", "dosha": "V"},
    "dry_scaly": {"label": "dry, rough or scaly", "dosha": "V"},
    "red": {"label": "red, coppery or inflamed", "dosha": "P"},
    "pus": {"label": "pus or a lot of oozing with heat", "dosha": "P"},
    "sticky_ooze": {"label": "sticky discharge, thick or raised patch", "dosha": "K"},
    "pale_white": {"label": "pale or white colour", "dosha": "K"},
    "dark": {"label": "dark, blackish or brownish colour", "dosha": "V"},
    "fast_spread": {"label": "spreads quickly", "dosha": "P"},
    "cold_worse": {"label": "worse in cold weather", "dosha": "V"},
    "heat_worse": {"label": "worse in heat or sun", "dosha": "P"},
}
SYMPTOM_FREE = {"duration": "how long they have had it", "location": "where on the body",
                "trigger": "what makes it worse or started it"}
DOSHA_LINE = {
    "V": "Vata is prominent (dry, rough, scaly, painful, dark): favour ghee-based medicines (e.g. Mahatiktaka "
         "ghrita, Panchatikta ghrita), oil applications and moisturising, warm unctuous food.",
    "P": "Pitta is prominent (burning, red, pus, spreading): favour bitter cooling herbs (Nimba, Guduchi, Chandana, "
         "Manjishtha, Sariva), cooling pastes and ghee (Shatadhauta ghrita), virechana under a Vaidya, and avoid "
         "spicy, sour food and sun.",
    "K": "Kapha is prominent (itching, thick, sticky, pale): favour drying, scraping herbs and applications "
         "(Khadira, Nimba, Haridra, Gandhaka, Chakramarda lepa), light dry food, exercise, and avoid curd, sweets "
         "and day sleep.",
}

# Words people use for each condition (to answer text-only questions before a photo).
TEXT_TERMS = {
    "Acne and Rosacea Photos": ["acne", "pimple", "pimples", "rosacea", "muhase", "muhaase", "mahase", "दाने चेहरे",
                                "मुंहासे", "मुहांसे"],
    "Eczema Photos": ["eczema", "dermatitis", "ekzima", "एक्ज़िमा", "एक्जिमा", "khujli", "खुजली", "itchy skin"],
    "Psoriasis pictures Lichen Planus and related diseases": ["psoriasis", "sorayasis", "सोरायसिस", "lichen planus",
                                                              "scaly patch"],
    "Tinea Ringworm Candidiasis and other Fungal Infections": ["ringworm", "tinea", "fungal", "fungus", "daad",
                                                               "दाद", "candida", "jock itch"],
    "Light Diseases and Disorders of Pigmentation": ["vitiligo", "white patch", "white patches", "safed daag",
                                                     "सफ़ेद दाग", "सफेद दाग", "melasma", "jhaiyan", "झाइयां", "झाइयाँ",
                                                     "pigmentation", "leucoderma"],
    "Urticaria Hives": ["hives", "urticaria", "pitti", "पित्ती", "wheals"],
    "Scabies Lyme Disease and other Infestations and Bites": ["scabies", "khaaj", "khaj", "खाज", "insect bite", "bites"],
    "Hair Loss Photos Alopecia and other Hair Diseases": ["hair loss", "hair fall", "alopecia", "baal jhad", "बाल झड़",
                                                          "dandruff", "rusi", "रूसी", "bald"],
    "Nail Fungus and other Nail Disease": ["nail fungus", "nail infection", "naakhun", "नाखून"],
    "Warts Molluscum and other Viral Infections": ["wart", "warts", "masse", "massa", "मस्से", "मस्सा", "molluscum"],
    "Melanoma Skin Cancer Nevi and Moles": ["mole", "moles", "melanoma", "तिल"],
    "Cellulitis Impetigo and other Bacterial Infections": ["boil", "boils", "phoda", "फोड़ा", "impetigo", "cellulitis",
                                                           "pus"],
    "Herpes HPV and other STDs Photos": ["herpes", "cold sore", "shingles", "genital"],
    "Poison Ivy Photos and other Contact Dermatitis": ["contact dermatitis", "allergy from", "rash from cream",
                                                       "detergent rash"],
    "Atopic Dermatitis Photos": ["atopic"],
}


def entry_text(label):
    """The KB entry as compact notes for the chat model."""
    e = SKIN[label]
    return "\n".join([
        f"Condition group: {e['name']['en']} (image class: {label})",
        f"Ayurvedic view: {e['ayurveda']} Doshas: {e['doshas']}.",
        "Internal herbs and formulations (usual adult doses; to be individualised by a Vaidya): " + "; ".join(e["internal"]),
        "External applications: " + "; ".join(e["external"]),
        f"Diet: {e['diet']}",
        f"Lifestyle: {e['lifestyle']}",
        f"Procedures: {e['procedures']}",
        f"When to see a doctor: {e['doctor']}",
        f"References: {e['refs']}",
    ])


assert all(set(e["name"]) == {"en", "hi", "hl"} for e in SKIN.values())
assert len(SKIN) == 23
