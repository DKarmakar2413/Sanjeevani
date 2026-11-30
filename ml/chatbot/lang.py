"""Language detection and keyword matching for English, Hindi (Devanagari) and Hinglish (romanised Hindi)."""
import re

DEVANAGARI = re.compile(r"[ऀ-ॿ]")
LATIN = re.compile(r"[A-Za-z]")
WORD = re.compile(r"[a-z']+")

# Frequent romanised-Hindi words that are not English words (kept short so English text does not trigger it).
HINGLISH = set("""
hai hain ho hota hoti hote tha thi the hun hoon hu mera meri mere mujhe mujhko main mai hum humko hamara aap aapka
aapki aapke apna apni apne tum tumhara kya kyun kyon kaise kaisa kaisi kab kahan kitna kitni kitne nahi nahin na
bahut bohot zyada jyada kam thoda thodi accha achha acha achhi theek thik sab kuch kuchh koi bhi aur ya lekin par
pe se ko ka ki ke mein me mai ek do teen raat din subah shaam roz rozana khana khaana khane khaane pina peena paani
pani neend nind sona sota soti sote pet bhookh bhuk lagti lagta lagte jaldi dheere dheeme garmi sardi thand thandi
garam baarish barsaat mausam twacha tvacha chamdi baal naakhun nakhun maatha shareer sharir wazan vajan motapa
thakan thakaan kamzori kamjor kamzor beemar bimar dard pasina paseena kabz dast gussa chinta tanav tension wala
wali wale hoti hua hui hue karta karti karte karna karo karein karun kar raha rahi rahe rehta rehti rehte jata
jati jate jaata jaati jaate milta milti milte bata batao bataiye batayein chahiye chahta chahti sakta sakti sakte
jab tab phir fir abhi yaar haan han ji shuru namaste dhanyavaad dhanyawad shukriya madad salah upay ilaaj dawai
dawa jadi booti khayein khaun karun kaun kaunsa kisi kuchh waisa aisa jaisa jaise
""".split())


def detect(text):
    """'hi' if mostly Devanagari, 'hl' if romanised Hindi, 'en' otherwise; None if there is too little to tell."""
    dev, lat = len(DEVANAGARI.findall(text)), len(LATIN.findall(text))
    if dev + lat == 0:
        return None
    if dev >= 0.3 * (dev + lat):
        return "hi"
    words = WORD.findall(text.lower())
    if not words:
        return None
    hits = sum(w in HINGLISH for w in words)
    if hits >= 2 and hits >= 0.2 * len(words) or (len(words) <= 3 and hits >= 1):
        return "hl"
    if len(words) < 2:
        return None  # "ok", "yes": keep the current language
    return "en"


def has_devanagari(text):
    return bool(DEVANAGARI.search(text))


def compile_terms(terms):
    """One regex for a list of terms: whole words for Latin terms, substrings for Devanagari ones."""
    parts = []
    for term in terms:
        if DEVANAGARI.search(term):
            parts.append(re.escape(term))
        else:
            parts.append(r"\b" + r"\s+".join(map(re.escape, term.split())) + r"\b")
    return re.compile("|".join(parts), re.I)
