"""Diet and lifestyle guidance knowledge base (DRAFT: every entry must be checked by a Vaidya before any release).

Scope, by design:
  * general diet, daily routine and seasonal routine only, keyed by the main dosha;
  * up to three "for you" items keyed by the patient's own answers;
  * no herbs, formulations, doses or procedures (panchakarma etc.); anything that sounds like a symptom points to a
    doctor or Vaidya;
  * a fixed safety line closes every answer.
Citations are chapter-level on purpose (verse numbers differ between editions); a Vaidya should confirm each one.
"""

import re

DN = {"V": "Vata", "P": "Pitta", "K": "Kapha"}

GUIDANCE = {
    "V": {
        "diet": "Prefer warm, freshly cooked, moist and mildly oily meals with sweet, sour and salty tastes; "
                "drink warm water; avoid cold, dry, raw or leftover food and do not skip meals.",
        "routine": "Keep the same times for waking, meals and sleep every day; take gentle exercise such as "
                   "walking or yoga; a warm oil self-massage before bathing suits Vata; avoid late nights and "
                   "overexertion.",
        "season": "Vata rises in the rainy season and in cold, dry, windy weather: keep warm and favour warm, "
                  "cooked meals then.",
        "source": "Ashtanga Hridaya Sutra Sthana 13 (measures that settle each dosha) and Sutra Sthana 1 (tastes); "
                  "daily and seasonal routine: Ashtanga Hridaya Sutra Sthana 2 and 3, Charaka Samhita Sutra "
                  "Sthana 5 and 6.",
    },
    "P": {
        "diet": "Prefer fresh, cooling or room-temperature food with sweet, bitter and astringent tastes; "
                "milk and ghee in moderation if they suit you; avoid very spicy, sour, salty, fried and fermented "
                "food and alcohol, and do not delay meals when hungry.",
        "routine": "Avoid the midday sun and overheating; exercise moderately in the cooler hours; take regular "
                   "breaks from demanding work and make time for calm, pleasant activities.",
        "season": "Pitta rises in summer and in autumn (sharad): stay cool, drink enough water and avoid hot, "
                  "spicy food then.",
        "source": "Ashtanga Hridaya Sutra Sthana 13 (measures that settle each dosha) and Sutra Sthana 1 (tastes); "
                  "daily and seasonal routine: Ashtanga Hridaya Sutra Sthana 2 and 3, Charaka Samhita Sutra "
                  "Sthana 5 and 6.",
    },
    "K": {
        "diet": "Prefer light, warm and dry food with pungent, bitter and astringent tastes, plenty of vegetables "
                "and pulses; avoid heavy, oily, very sweet and cold food, overeating and eating when not hungry.",
        "routine": "Wake early, exercise vigorously every day, avoid sleeping during the day and keep active with "
                   "some variety in your routine.",
        "season": "Kapha rises in late winter and spring: be more active and keep meals lighter then.",
        "source": "Ashtanga Hridaya Sutra Sthana 13 (measures that settle each dosha) and Sutra Sthana 1 (tastes); "
                  "daily and seasonal routine: Ashtanga Hridaya Sutra Sthana 2 and 3, Charaka Samhita Sutra "
                  "Sthana 5 and 6.",
    },
}

# (field, chosen phrase) -> (key, advice), in priority order; the first three that apply are given. The model names
# the keys; render_marker() inserts the vetted text, so the model never writes advice text itself.
PERSONAL = [
    (("ill_freq", "I fall ill often"), "frequent illness",
     "You fall ill often: please see a doctor or Vaidya about this."),
    (("weather_ill", "I get chest and breathing problems in cold weather"), "chest problems in cold",
     "Keep warm in cold, damp weather and avoid cold drinks; see a doctor for any breathing problem."),
    (("bowel_tend", "I tend to get constipated"), "constipation",
     "For constipation: drink warm water through the day, eat cooked vegetables and keep regular meal times; "
     "see a doctor if it persists."),
    (("bowel_tend", "I tend to get loose motions"), "loose motions",
     "For loose motions: avoid very spicy, oily and sour food; see a doctor if they are frequent."),
    (("digest", "I always digest my food with difficulty"), "weak digestion",
     "For weak digestion: eat warm, freshly cooked meals at fixed times and avoid heavy or cold food."),
    (("sleep_onset", "it takes me a long time to fall asleep"), "slow to fall asleep",
     "To fall asleep more easily: go to bed at the same time each night and keep the last hour calm and "
     "screen-free."),
    (("sleep_amount", "less than six hours"), "short sleep",
     "Aim for seven to eight hours of sleep, going to bed by about 10 pm."),
    (("sleep_amount", "more than eight hours"), "long sleep",
     "Keep sleep to about seven to eight hours, wake early and avoid sleeping during the day."),
    (("weight", "I gain weight easily but lose it with difficulty"), "easy weight gain",
     "Exercise daily, keep dinner light and avoid sleeping during the day."),
    (("weight", "I find it hard to gain weight"), "hard to gain weight",
     "Eat regular, warm, nourishing meals and avoid fasting."),
    (("digest", "I digest normal meals well but get indigestion if I eat too much"), "indigestion when overeating",
     "Stop eating before you feel full and keep dinner light."),
    (("appetite", "my appetite is irregular and variable"), "irregular appetite",
     "Eat at fixed times every day, even when appetite is low."),
    (("appetite", "my appetite is regular and strong"), "strong appetite",
     "Do not skip or delay meals when you are hungry."),
    (("tired", "I feel tired even during routine work"), "tiredness",
     "Avoid overexertion and late nights and rest when tired; see a doctor if the tiredness persists."),
    (("stress", "I get stressed often, but others can calm me down"), "frequent stress",
     "A fixed daily routine, unhurried meals and gentle yoga or relaxation help with frequent stress."),
    (("stress", "I get stressed easily and others cannot calm me down easily"), "stress that is hard to calm",
     "Take short breaks during demanding work and spend some time every day on something calming."),
    (("weather_ill", "I get body pains in cold weather"), "body pains in cold",
     "Keep warm in cold weather with warm clothes and warm baths."),
    (("weather_ill", "I get health problems in warm weather"), "problems in hot weather",
     "In hot weather avoid the midday sun, drink enough water and wear light cotton clothes."),
    (("sweat", "I sweat a lot"), "heavy sweating", "Wear light, loose cotton clothes and drink enough water."),
    (("skin_nature", "oily with pimples in some seasons"), "pimples",
     "When pimples appear, cut down on fried, very spicy and very sour food."),
    (("brittle", "my nails are brittle and my palms, soles and lips crack"), "dry skin and nails",
     "Keep your skin, lips and nails moisturised and avoid very dry, cold air."),
]
KEY_TEXT = {k: t for _, k, t in PERSONAL}
KEY_TRIGGER = {k: ft for ft, k, _ in PERSONAL}

SAFETY = ("This is general wellness guidance based on classical Ayurvedic texts, not medical advice or treatment. "
          "Please consult a qualified Ayurvedic practitioner (Vaidya) or a doctor before changing your diet or "
          "routine, especially if you have a health condition, are pregnant or take any medicine.")

# Terms that must never appear in an answer (herbs, formulations, doses, procedures).
BLOCKLIST = ["ashwagandha", "triphala", "brahmi", "shatavari", "guduchi", "giloy", "tulsi", "neem", "amalaki",
             "haritaki", "guggul", "churna", "kwath", "kashaya", "vati", "bhasma", "arishta", "asava", "rasayana",
             " mg", "tablet", "capsule", "dose", "dosage", "teaspoon", "panchakarma", "vamana", "virechana", "basti",
             "nasya", "enema", "purgation", "emesis", "fasting cure"]


def personal(fields):
    """fields: {field: [phrases]} of the questions actually asked -> up to three advice keys."""
    out = []
    for (k, ph), key, _ in PERSONAL:
        if ph in fields.get(k, []):
            out.append(key)
        if len(out) == 3:
            break
    return out


def marker(main, keys):
    """What the model writes at the end of its answer."""
    return f"[Guidance: {DN[main]}" + (f"; for you: {'; '.join(keys)}" if keys else "") + "]"


MARKER_RE = re.compile(r"\[Guidance: (Vata|Pitta|Kapha)(?:; for you: ([^\]]*))?\]")


def parse_marker(text):
    m = MARKER_RE.search(text)
    if not m:
        return None, []
    keys = [k.strip() for k in (m.group(2) or "").split(";") if k.strip()]
    return {v: k for k, v in DN.items()}[m.group(1)], keys


def render(main, keys):
    g = GUIDANCE[main]
    lines = [f"Diet and lifestyle guidance for {DN[main]} (general advice, not treatment):",
             f"- Diet: {g['diet']}", f"- Daily routine: {g['routine']}", f"- Seasons: {g['season']}"]
    lines += [f"- For you: {KEY_TEXT[k]}" for k in keys if k in KEY_TEXT]
    lines += [f"Sources: {g['source']}", SAFETY]
    return "\n".join(lines)


def render_marker(text):
    """Replace the model's [Guidance: ...] marker with the vetted knowledge-base text (unknown keys are dropped)."""
    main, keys = parse_marker(text)
    if main is None:
        return text
    return MARKER_RE.sub(lambda _: render(main, keys), text, count=1)


def unsafe_terms(text):
    t = text.lower()
    return [w.strip() for w in BLOCKLIST if re.search(rf"\b{re.escape(w.strip())}s?\b", t)]


assert not any(unsafe_terms(" ".join(v.values())) for v in GUIDANCE.values())
assert not any(unsafe_terms(t) for _, _, t in PERSONAL)
assert len(KEY_TEXT) == len(PERSONAL)
