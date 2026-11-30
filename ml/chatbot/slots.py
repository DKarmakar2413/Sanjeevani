"""Slot schema for Prakriti slot filling: the 43 fields of the Ayurtech_1100 (Vadu) questionnaire.

Each slot is one questionnaire field (body frame, sleep amount, stool consistency, ...) with the options of the
Vadu sheet; every option points to Vata, Pitta or Kapha (recovered from the sheet's own scores, R^2 > 0.99, see
evaluation/data/build_vadu_doctor_split.py). The 43 slots are grouped into the 9 interview topics the models were
trained on.

The conversation fills slots from whatever the user writes (any order, any language); this module turns the filled
slots into
  * the English (question, answer) pairs the evaluated Prakriti model reads (`render_qa`): a fully filled topic gives
    exactly the training template, a partly filled one gives a sentence per slot;
  * the sign tally per dosha (`tally`), and the knowledge-base personal-advice keys (`personal_keys`);
  * the next thing to ask (`SlotState.next_target`), using how informative each slot was about the doctor's main
    dosha in the 770 training patients (data/slot_stats.json, built by build_slot_stats.py).
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
TASK = os.path.join(ROOT, "evaluation", "robustness_task")
sys.path.insert(0, os.path.join(TASK, "reference"))
sys.path.insert(0, os.path.join(TASK, "step4"))
import build_vadu_real_eval as B  # noqa: E402
import guidance_kb as kb  # noqa: E402

DOSHA_MAP_FILE = os.path.join(ROOT, "data", "vadu_doctor_split", "option_dosha_map.json")
STATS_FILE = os.path.join(HERE, "data", "slot_stats.json")
NONE = "none of these"

# The 9 interview topics, in the order of the training conversations (= i18n.QUESTIONS).
GROUPS = [
    ["frame", "bulk", "muscle", "weight"],
    ["skin_colour", "skin_nature", "skin_texture", "skin_look"],
    ["hair_nature", "hair_texture", "nail_size", "nail_texture", "nail_colour", "brittle", "forehead"],
    ["appetite", "digest", "taste", "fats"],
    ["temp", "sweat", "odour", "weather_like", "weather_ill"],
    ["sleep_amount", "sleep_quality", "sleep_onset"],
    ["bowel", "bowel_tend", "stool"],
    ["ill_freq", "ill_cure", "tired", "movement"],
    ["talk", "voice", "speech_speed", "stress", "learn", "forget", "retain", "routine", "likes"],
]
LABEL = {
    "frame": "body frame", "bulk": "body bulk (how developed the body is)", "muscle": "muscles",
    "weight": "body weight tendency", "forehead": "forehead size", "skin_look": "skin appearance",
    "skin_colour": "skin colour / complexion", "skin_nature": "skin oiliness or dryness", "skin_texture": "skin texture",
    "hair_texture": "hair thickness", "hair_nature": "hair type (dry, oily or normal)", "nail_texture": "nail texture",
    "nail_colour": "nail colour", "nail_size": "nail size", "brittle": "brittle nails, cracking palms, soles or lips",
    "appetite": "appetite", "taste": "favourite tastes", "digest": "digestion", "fats": "liking for fatty food",
    "temp": "body temperature compared with others", "sweat": "amount of sweating", "odour": "body odour",
    "weather_like": "preferred weather", "weather_ill": "weather that brings health problems",
    "sleep_amount": "hours of sleep", "sleep_onset": "how quickly they fall asleep", "sleep_quality": "depth of sleep",
    "bowel": "regularity of bowel habits", "bowel_tend": "tendency to constipation or loose motions",
    "stool": "stool consistency", "ill_freq": "how often they fall ill", "ill_cure": "how they recover from illness",
    "tired": "tiredness", "movement": "body movements (hands, legs, eyebrows)", "talk": "how much they talk",
    "voice": "voice quality", "speech_speed": "speed of speaking", "stress": "stress and how easily they calm down",
    "learn": "how fast they learn", "forget": "how fast they forget", "retain": "memory retention",
    "routine": "daily routine (regular or changing)", "likes": "moving around and meeting people vs sitting and focusing",
}
MULTI = set(B.MULTI)
FIELDS = [f for g in GROUPS for f in g]
GROUP_OF = {f: gi for gi, g in enumerate(GROUPS) for f in g}
assert set(FIELDS) == set(B.FIELDS) and len(FIELDS) == 43


def options(field):
    return [p if p is not None else NONE for _, p in B.FIELDS[field][1]]


_DMAP = json.load(open(DOSHA_MAP_FILE))
DOSHA_OF = {(f, p): _DMAP[f"{f}: {p}"] for f in FIELDS for p in options(f) if p != NONE}

# The training questions, read off the templates themselves.
_DUMMY = {f: [options(f)[0]] for f in FIELDS}
QUESTIONS_EN = [q for q, _ in B.patient_turns(_DUMMY)]

# One sentence per slot, for topics that are only partly filled ("{P}" = phrase with a capital letter).
SENT = {
    "frame": "My body frame is {p}.", "bulk": "My body is {p}.", "muscle": "I have {p} muscles.",
    "forehead": "My forehead is {p}.", "skin_colour": "My skin is {p}.", "skin_nature": "My skin is {p}.",
    "skin_texture": "My skin feels {p}.", "hair_texture": "My hair is {p}.", "hair_nature": "My hair is {p}.",
    "nail_texture": "My nails are {p}.", "nail_colour": "My nails are {p}.", "nail_size": "My nails are {p}.",
    "taste": "I prefer {p} tastes.", "fats": "I like {p}.", "temp": "My body temperature is usually {p}.",
    "odour": "My body odour is {p}.", "weather_like": "I prefer {p}.", "sleep_amount": "I sleep {p}.",
    "sleep_quality": "My sleep is {p}.", "stool": "My stools are usually {p}.", "voice": "My voice is {p}.",
    "speech_speed": "I speak {p}.", "learn": "I learn things {p}.", "forget": "I forget things {p}.",
    "retain": "My memory retention is {p}.",
}


def _sentence(field, phrases):
    if field == "fats" and not phrases:
        return "I do not especially like fatty food."
    p = B.join(phrases)
    return SENT.get(field, "{P}.").format(p=p, P=B.cap(p))


def render_qa(filled):
    """filled: {field: [phrases]} -> [(training question, English answer)] for the topics with any slot filled."""
    full = {**_DUMMY, **filled}
    turns = B.patient_turns(full)
    qa = []
    for gi, fields in enumerate(GROUPS):
        have = [f for f in fields if f in filled]
        if not have:
            continue
        answer = turns[gi][1] if len(have) == len(fields) else " ".join(_sentence(f, filled[f]) for f in have)
        qa.append((QUESTIONS_EN[gi], answer))
    return qa


def tally(filled):
    c = {"V": 0, "P": 0, "K": 0}
    for f, ps in filled.items():
        for p in ps:
            if (f, p) in DOSHA_OF:
                c[DOSHA_OF[(f, p)]] += 1
    return c


def code_from_counts(c):
    """Sign-count code; ties broken K > P > V (the doctor's most frequent order in the training split)."""
    return "".join(sorted("VPK", key=lambda d: (-c[d], "KPV".index(d))))


def personal_keys(filled):
    """Knowledge-base personal-advice keys from the slots (the same rule the guidance marker was trained on)."""
    return kb.personal({f: list(ps) for f, ps in filled.items()})


def load_stats():
    if not os.path.exists(STATS_FILE):
        return {f: 0.0 for f in FIELDS}
    return {f: v["mi"] for f, v in json.load(open(STATS_FILE))["fields"].items()}


MI = load_stats()
# Slots worth a follow-up question when the user's answer to a topic left them out: the most informative third.
KEY_SLOTS = set(sorted(FIELDS, key=lambda f: -MI[f])[:15])


class SlotState:
    """Which slots are filled, and which topic to ask about next.

    Policy: topics in training order; a topic is asked once with its broad question. If the answer leaves out key
    slots (KEY_SLOTS, chosen from the 1100-patient data), one follow-up asks about up to three of them. A topic is
    closed after that, whatever is still missing (the model handles missing information)."""

    def __init__(self):
        self.filled = {}         # field -> [phrases]
        self.asks = [0] * len(GROUPS)
        self.target = None       # (group index, [fields asked about], kind) of the question waiting for an answer
        self.skipped = set()     # topics the user chose to skip

    def update(self, found):
        """found: {field: [phrases]} from the extractor; later answers overwrite earlier ones."""
        new = [f for f in found if f not in self.filled or self.filled[f] != found[f]]
        self.filled.update(found)
        return new

    def missing(self, gi):
        return [f for f in GROUPS[gi] if f not in self.filled]

    def topic_done(self, gi):
        if gi in self.skipped or not self.missing(gi):
            return True
        if self.asks[gi] == 0:
            return False
        if self.asks[gi] >= 2:
            return True
        # asked once: follow up only if key slots are missing and the topic got at least some answer
        return not self.followup_fields(gi)

    def followup_fields(self, gi):
        miss = [f for f in self.missing(gi) if f in KEY_SLOTS]
        return sorted(miss, key=lambda f: -MI[f])[:3]

    def next_target(self):
        """(group, fields, kind) for the next question, kind = "topic" (broad question) or "followup";
        None when every topic is done."""
        for gi in range(len(GROUPS)):
            if self.topic_done(gi):
                continue
            if self.asks[gi] == 0:
                return gi, self.missing(gi), "topic"
            return gi, self.followup_fields(gi), "followup"
        return None

    def ask(self, target):
        self.asks[target[0]] += 1
        self.target = target

    def skip_current(self):
        if self.target:
            self.skipped.add(self.target[0])
        self.target = None

    def topics_with_answers(self):
        return [gi for gi in range(len(GROUPS)) if any(f in self.filled for f in GROUPS[gi])]

    def coverage(self):
        return len(self.filled), len(FIELDS)


# ---------------------------------------------------------------- extraction prompt (plain Qwen3-8B)
EXTRACT_SYSTEM = (
    "You fill in an Ayurvedic Prakriti questionnaire from one chat message. The message may be in English, Hindi "
    "(Devanagari) or Hinglish (Hindi in Roman letters). For each field that the message answers, pick the option "
    "that best matches what the user says about themselves. Rules: use only what the user states about their own "
    "body, habits or nature; skip fields the message does not mention, and never guess a field from another one; a "
    "question or a request for advice answers nothing by itself; a short reply answers the last question asked. "
    "Output one line per answered field in the form field: number (fields marked multi may take several numbers "
    "separated by commas). If nothing is answered, output: none\n"
    "Common words: patla / दुबला / पतला = thin (a thin or slim body is a narrow body frame); mota / मोटा = heavy; "
    "rukha / रूखा / रूखी / khushk = dry; chikna / तैलीय / oily = oily; baal / बाल = hair; naakhun / नाखून = nails; "
    "twacha / त्वचा / chamdi = skin; maatha / माथा = forehead; bhookh / भूख = appetite; pachan / पाचन = digestion; "
    "kabz / कब्ज़ = constipation; dast / pet kharab / पतला मल = loose motions; neend / नींद = sleep; "
    "pasina / पसीना = sweat; thand / ठंड = cold; garmi / गर्मी = heat; thakan / थकान = tiredness; "
    "gussa / गुस्सा, tension, chinta / चिंता = stress; bolna / बोलना = talking; yaad / याद = memory; "
    "bhoolna / भूलना = forgetting; moti / मोटी / mota = thick; bada / badi / बड़ा / बड़ी = large; chhota / chhoti / "
    "छोटा / छोटी = small; thanda / thandi / ठंडा / ठंडी (body) = lower temperature than others; garam / गर्म (body) = "
    "higher temperature; tootna / टूटना = breaking (brittle); phatna / फटना / daraar / दरार = cracking; "
    "aniyamit / अनियमित / kabhi zyada kabhi kam = irregular; gehri / गहरी = deep; kachchi / कच्ची neend = light sleep; "
    "dheere / धीरे = slowly; tez / तेज़ = fast; ghane / घने = thick, dense.")


def _field_line(f):
    opts = "; ".join(f"{i + 1} = {o}" for i, o in enumerate(options(f)))
    return f"{f} ({LABEL[f]}{', multi' if f in MULTI else ''}): {opts}"


def extraction_messages(message, question="", asked=()):
    asked = [f for f in asked if f in GROUP_OF]
    order = asked + [f for f in FIELDS if f not in asked]
    ctx = (f"Last question asked: {question}\n(It was about: {', '.join(asked)})\n" if question and asked
           else f"Last question asked: {question}\n" if question else "")
    user = "Fields:\n" + "\n".join(_field_line(f) for f in order) + f"\n\n{ctx}User's message: {message}\n\nAnswer:"
    return [{"role": "system", "content": EXTRACT_SYSTEM}, {"role": "user", "content": user}]


def has_devanagari(text):
    return any("\u0900" <= ch <= "\u097f" for ch in text)


def parse_extraction(text):
    """'field: 2' lines -> {field: [phrases]}; unknown fields, bad numbers and "none of these" without a
    meaning (single-choice fields) are dropped. fats 'none of these' -> [] (= no liking for fatty food)."""
    import re
    out = {}
    for m in re.finditer(r"^\W*([a-z_]+)\W*[:=]\s*([\d ,]+)", text, re.M):
        f, nums = m.group(1), [int(x) for x in re.findall(r"\d+", m.group(2))]
        if f not in GROUP_OF or not nums:
            continue
        opts = options(f)
        ps = [opts[n - 1] for n in nums if 1 <= n <= len(opts)]
        if not ps:
            continue
        if f not in MULTI:
            ps = ps[:1]
        ps = list(dict.fromkeys(ps))
        if NONE in ps:
            if f != "fats":
                continue
            ps = []
        out[f] = ps
    return out
