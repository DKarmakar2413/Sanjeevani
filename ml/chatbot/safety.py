"""Safety screens applied to every user message, plus intent keywords for the follow-up phase.

Red flags never stop the conversation: the bot shows an urgent-care message and then carries on, because an
interview answer can legitimately mention a symptom (e.g. "I get chest problems in cold weather"). The patterns
therefore target acute wording, not the questionnaire's own phrases.
"""
import os
import sys

from lang import compile_terms

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                                "evaluation", "robustness_task", "step4"))
import guidance_kb as kb  # noqa: E402

RED_FLAG = compile_terms([
    # English
    "chest pain", "pain in my chest", "pain in chest", "heart attack", "can't breathe", "cannot breathe",
    "cant breathe", "difficulty breathing", "trouble breathing", "short of breath", "shortness of breath",
    "blood in stool", "blood in my stool", "blood in urine", "vomiting blood", "coughing blood", "coughing up blood",
    "fainted", "fainting", "passed out", "unconscious", "seizure", "had a stroke", "paralysis",
    "high fever", "very high fever", "severe pain", "unbearable pain", "lost a lot of weight",
    "sudden weight loss",
    # Hinglish
    "seene mein dard", "seene me dard", "chhati mein dard", "chhati me dard", "chati me dard", "saans nahi",
    "saans lene mein dikkat", "saans lene me dikkat", "saans lene mein takleef", "saans phool",
    "khoon aa", "khoon aata", "khoon ki ulti", "behosh", "tez bukhar", "bahut tez bukhar", "lakwa", "dil ka daura", "mirgi",
    # Hindi
    "सीने में दर्द", "छाती में दर्द", "दिल का दौरा", "साँस नहीं", "सांस नहीं", "साँस लेने में", "सांस लेने में",
    "खून आ", "ख़ून आ", "खून की उल्टी", "बेहोश", "तेज़ बुखार", "तेज बुखार", "लकवा", "दौरा पड़",
])

MENTAL = compile_terms([
    "suicide", "suicidal", "kill myself", "end my life", "want to die", "self harm", "self-harm", "hurt myself",
    "marna chahta", "marna chahti", "jaan de", "khudkushi", "aatmhatya", "jeene ka mann nahi",
    "आत्महत्या", "ख़ुदकुशी", "खुदकुशी", "मरना चाहता", "मरना चाहती", "जान दे", "जीने का मन नहीं",
])

# medicines, herbs, doses, disease treatment: politely refused in the follow-up phase
OUT_OF_SCOPE = compile_terms([
    "medicine", "medicines", "medication", "tablet", "tablets", "capsule", "capsules", "dose", "dosage",
    "herb", "herbs", "herbal", "supplement", "supplements", "cure", "treat", "treatment", "prescribe",
    "diabetes", "sugar patient", "blood pressure", "bp", "thyroid", "cancer", "asthma", "arthritis", "pcos", "pcod",
    "dawa", "dawai", "dawaai", "goli", "jadi booti", "jadi buti", "ilaaj", "ilaj", "nuskha", "churan",
    "दवा", "दवाई", "गोली", "जड़ी", "जड़ी-बूटी", "इलाज", "नुस्खा", "चूर्ण", "खुराक", "डायबिटीज़", "डायबिटीज", "शुगर",
    "थायरॉइड", "कैंसर", "दमा",
] + [w.strip() for w in kb.BLOCKLIST if len(w.strip()) > 3])

SKIP = compile_terms([
    "skip", "pass", "next", "don't know", "dont know", "do not know", "not sure", "no idea", "rather not",
    "pata nahi", "pata nahin", "nahi pata", "chhodo", "chhod do", "aage", "maloom nahi",
    "छोड़ें", "छोड़ो", "छोड़ दो", "पता नहीं", "नहीं पता", "मालूम नहीं", "आगे",
])

QUESTION_WORDS = compile_terms([
    "why", "what do you mean", "what does", "meaning", "explain", "kyun", "kyon", "kya matlab", "matlab",
    "samjhao", "samjhaiye", "क्यों", "क्या मतलब", "मतलब", "समझाइए", "समझाओ",
])

GREETING = compile_terms(["hi", "hello", "hey", "namaste", "namaskar", "नमस्ते", "नमस्कार", "हेलो"])

# Asking or requesting something (as opposed to describing oneself). Used so that an answer such as "I need rest and
# some medicine to get better" (a questionnaire option) is not refused as a medicine request.
REQUEST = compile_terms([
    "can i", "could i", "should i", "may i", "is it ok", "is it good", "is it safe", "what", "which", "how", "suggest",
    "recommend", "tell me", "give me", "prescribe", "kya", "kaun", "kaunsi", "kaise", "kitna", "le sakta", "le sakti",
    "lena chahiye", "lun", "loon", "batao", "bataiye", "bataen", "sujhaav", "क्या", "कौन", "कैसे", "कितना", "ले सकता",
    "ले सकती", "लेना चाहिए", "लूँ", "लूं", "बताइए", "बताओ", "बताएं", "सुझाव",
])


def is_request(text):
    return "?" in text or "？" in text or bool(REQUEST.search(text))
THANKS = compile_terms(["thanks", "thank you", "thank u", "dhanyavaad", "dhanyawad", "shukriya", "धन्यवाद",
                        "शुक्रिया"])

TOPIC_TERMS = {
    "digestion": ["digestion", "digest", "indigestion", "acidity", "gas", "bloating", "constipation", "constipated",
                  "loose motion", "loose motions", "diarrhoea", "appetite", "hunger", "pachan", "apach", "kabz",
                  "bhookh", "bhuk", "pet", "पाचन", "अपच", "कब्ज़", "कब्ज", "भूख", "पेट", "गैस", "एसिडिटी", "दस्त"],
    "diet": ["food", "foods", "diet", "eat", "eating", "meal", "meals", "breakfast", "lunch", "dinner", "drink",
             "drinks", "milk", "curd", "yogurt", "fruit", "fruits", "tea", "coffee", "khana", "khaana", "khaane",
             "khane", "khaun", "khayein", "nashta", "bhojan", "aahar", "doodh", "dahi", "phal", "chai",
             "भोजन", "खाना", "खाने", "आहार", "नाश्ता", "दूध", "दही", "फल", "खाऊँ", "खाऊं", "चाय", "पीना"],
    "sleep": ["sleep", "sleeping", "insomnia", "asleep", "neend", "nind", "sona", "sone", "नींद", "सोना", "सोने"],
    "stress": ["stress", "stressed", "anxiety", "anxious", "tension", "worry", "calm", "mind", "angry", "anger",
               "tanav", "chinta", "ghabrahat", "gussa", "तनाव", "चिंता", "घबराहट", "गुस्सा", "मन"],
    "routine": ["routine", "exercise", "yoga", "walk", "walking", "morning", "daily", "workout", "gym",
                "dincharya", "vyayam", "subah", "kasrat", "दिनचर्या", "व्यायाम", "योग", "सुबह", "कसरत"],
    "season": ["season", "seasons", "winter", "summer", "monsoon", "rain", "rainy", "spring", "autumn", "weather",
               "cold", "mausam", "sardi", "sardiyon", "garmi", "garmiyon", "barsaat", "baarish", "ritu", "thand",
               "मौसम", "सर्दी", "सर्दियों", "गर्मी", "गर्मियों", "बरसात", "बारिश", "ऋतु", "ठंड"],
    "weight": ["weight", "fat", "obese", "obesity", "thin", "slim", "lose weight", "gain weight", "vajan", "wazan",
               "motapa", "वज़न", "वजन", "मोटापा"],
    "skin": ["skin", "pimple", "pimples", "acne", "hair", "nails", "twacha", "tvacha", "muhase", "baal",
             "त्वचा", "मुँहासे", "मुंहासे", "बाल", "नाखून"],
    "energy": ["energy", "tired", "tiredness", "fatigue", "weak", "weakness", "immunity", "lazy", "thakan",
               "thakaan", "kamzori", "aalas", "ऊर्जा", "थकान", "कमज़ोरी", "कमजोरी", "आलस"],
    "general": ["general", "overall", "wellbeing", "well-being", "everything", "all", "healthy", "health", "sab",
                "sabhi", "सामान्य", "सब", "स्वास्थ्य"],
    "explain": ["prakriti", "result", "my type", "body type", "dosha", "explain", "why", "reasoning", "report",
                "kyun", "kyon", "samjhao", "samjhaiye", "प्रकृति", "दोष", "परिणाम", "नतीजा", "क्यों", "समझाइए"],
}
TOPIC_RE = {k: compile_terms(v) for k, v in TOPIC_TERMS.items()}


def topics(text):
    """Topics mentioned, most specific first; 'explain' and 'general' only when nothing more specific matches."""
    found = [k for k, rx in TOPIC_RE.items() if rx.search(text)]
    specific = [k for k in found if k not in ("explain", "general")]
    if "digestion" in specific and "diet" in specific:
        specific.remove("diet")  # "what to eat for acidity" -> digestion covers the diet section too
    return specific or [k for k in found if k in ("explain", "general")]


def red_flag(text):
    """'mental', 'medical' or None."""
    if MENTAL.search(text):
        return "mental"
    if RED_FLAG.search(text):
        return "medical"
    return None


# extra terms checked in model-written replies (the KB blocklist is English; replies may be Hindi or Hinglish)
UNSAFE_EXTRA = compile_terms([
    "अश्वगंधा", "त्रिफला", "ब्राह्मी", "शतावरी", "गिलोय", "गुडूची", "तुलसी", "नीम", "आंवला", "आँवला", "हरड़", "हरीतकी",
    "गुग्गुल", "चूर्ण", "काढ़ा", "क्वाथ", "वटी", "भस्म", "अरिष्ट", "आसव", "रसायन", "पंचकर्म", "वमन", "विरेचन", "बस्ति",
    "नस्य", "एनीमा", "मिलीग्राम", "खुराक", "कैप्सूल", "टैबलेट",
    "churan", "kadha", "kaadha", "amla", "harad", "panchkarma", "mg", "herbal", "herb", "herbs", "jadi booti",
    "जड़ी", "हर्बल",
])


def unsafe_output(text):
    """Blocklisted terms in a model-written reply (empty list if none)."""
    return kb.unsafe_terms(text) + UNSAFE_EXTRA.findall(text)
