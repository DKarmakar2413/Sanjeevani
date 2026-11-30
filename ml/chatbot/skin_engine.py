"""Skin-condition assistant: free chat in English, Hindi or Hinglish; a photo can be uploaded at any time.

  * Photo -> DINOv2 classifier fine-tuned on DermNet (23 condition groups, vision/) -> top 3 with probabilities.
  * The condition's Ayurvedic entry (skin_kb.py: classical correlate, doshas, internal herbs and formulations with
    usual doses, external applications, diet, lifestyle, procedures, when to see a doctor) grounds the reply.
  * Slot filling for symptoms: every message is read for the classical Kushtha signs (itching, burning, dryness,
    oozing, colour, spread...; Charaka Chikitsa 7) plus duration, location and trigger. The signs give the dosha
    involvement, which tailors the herbs. If a condition is known and the signs are still unknown, Sanjeevani asks for them
    once.
  * Without a photo, conditions named in the text (eczema, daad, safed daag, pitti...) are recognised, and Sanjeevani
    invites a photo.
Kept on purpose: emergency messages (112 / Tele-MANAS) and the knowledge base's "when to see a doctor" line, which
is shown prominently for possible cancers and serious systemic diseases.

Session.respond(text, image=None) yields {"kind": "say" | "status" | "partial", "text": ...}.
"""
import re
import traceback

import safety
import skin_kb as K
from lang import compile_terms, detect

LANG_DESC = {
    "en": "English",
    "hi": "Hindi, written in Devanagari script",
    "hl": "Hinglish: Hindi written in Roman (English) letters mixed with common English words, the way people type on "
          "WhatsApp; never use Devanagari",
}
REMIND = {"hl": "\n\n(Reply in Hinglish: Roman-script Hindi, not English and not Devanagari.)",
          "hi": "\n\n(हिन्दी में, देवनागरी लिपि में उत्तर दें।)", "en": ""}
T = {
    "greeting": {
        "en": "Namaste! I'm **Sanjeevani**, an Ayurvedic skin-care assistant. 📷 **Upload a photo** of the skin problem at any "
              "time and I'll tell you what it most likely is and how Ayurveda treats it (herbs, applications, diet, "
              "routine). You can also just describe it or ask anything, in English, हिन्दी or Hinglish.",
        "hi": "नमस्ते! मैं **संजीवनी** हूँ, आयुर्वेदिक त्वचा-देखभाल सहायक। 📷 किसी भी समय त्वचा की समस्या की **फ़ोटो अपलोड करें**, मैं "
              "बताऊँगा कि यह सबसे अधिक क्या हो सकता है और आयुर्वेद में इसका उपचार क्या है (जड़ी-बूटियाँ, लेप, आहार, दिनचर्या)। आप "
              "लिखकर भी बता या पूछ सकते हैं।",
        "hl": "Namaste! Main **Sanjeevani** hoon, Ayurvedic skin-care assistant. 📷 Kabhi bhi skin problem ki **photo upload "
              "karein**, main bataunga ki yeh sabse zyada kya ho sakta hai aur Ayurveda mein iska ilaaj kya hai (jadi-booti, "
              "lep, diet, routine). Aap likh kar bhi bata ya pooch sakte hain.",
    },
    "analysing": {"en": "Looking at your photo…", "hi": "आपकी फ़ोटो देख रहा हूँ…", "hl": "Aapki photo dekh raha hoon…"},
    "photo_head": {"en": "#### 📷 Photo analysis (AI model trained on DermNet; not a diagnosis)",
                   "hi": "#### 📷 फ़ोटो विश्लेषण (DermNet पर प्रशिक्षित AI मॉडल; यह निदान नहीं है)",
                   "hl": "#### 📷 Photo analysis (DermNet par trained AI model; yeh diagnosis nahi hai)"},
    "most_likely": {"en": "Most likely: **{name}** ({p}%)", "hi": "सबसे संभावित: **{name}** ({p}%)",
                    "hl": "Sabse sambhavit: **{name}** ({p}%)"},
    "also": {"en": "Also possible: {items}", "hi": "यह भी हो सकता है: {items}", "hl": "Yeh bhi ho sakta hai: {items}"},
    "low_conf": {"en": "⚠️ The model is not confident. A clear, well-lit close-up of the affected area (and one from a "
                       "little further away) will help.",
                 "hi": "⚠️ मॉडल को पक्का भरोसा नहीं है। प्रभावित जगह की साफ़, अच्छी रोशनी में पास से ली गई फ़ोटो (और एक थोड़ी दूर से) भेजें।",
                 "hl": "⚠️ Model ko pakka bharosa nahi hai. Affected jagah ki saaf, achhi roshni mein paas se li gayi photo "
                       "(aur ek thodi door se) bhejein."},
    "urgent": {"en": "🩺 **Please see a dermatologist soon:** {why}", "hi": "🩺 **कृपया जल्द त्वचा रोग विशेषज्ञ को दिखाएँ:** {why}",
               "hl": "🩺 **Please jaldi dermatologist ko dikhayein:** {why}"},
    "ask_symptoms": {
        "en": "To tailor the herbs to your dosha, tell me a little more: does it **itch, burn or hurt**? Is it **dry and "
              "scaly, or oozing**? What **colour** is it, is it **spreading**, and **how long** have you had it?",
        "hi": "जड़ी-बूटियों को आपके दोष के अनुसार चुनने के लिए थोड़ा और बताइए: क्या इसमें **खुजली, जलन या दर्द** है? क्या यह **रूखा "
              "और पपड़ीदार है या इससे पानी/मवाद निकलता है**? इसका **रंग** कैसा है, क्या यह **फैल रहा है**, और **कब से** है?",
        "hl": "Jadi-bootiyon ko aapke dosha ke hisaab se chunne ke liye thoda aur bataiye: kya isme **khujli, jalan ya "
              "dard** hai? Kya yeh **dry aur papdi wala hai ya isse paani/pus nikalta hai**? Iska **rang** kaisa hai, kya "
              "yeh **phail raha hai**, aur **kab se** hai?"},
    "invite_photo": {"en": "📷 If you can, upload a photo of it for a more specific answer.",
                     "hi": "📷 हो सके तो इसकी फ़ोटो अपलोड करें, ताकि मैं और सटीक बता सकूँ।",
                     "hl": "📷 Ho sake to iski photo upload karein, taaki main aur sahi bata sakoon."},
    "error": {"en": "Sorry, something went wrong. Please try again.", "hi": "क्षमा करें, कुछ गड़बड़ हुई। कृपया फिर कोशिश करें।",
              "hl": "Sorry, kuch gadbad ho gayi. Please dobara try karein."},
    "red_flag": {"en": "🚨 If this is happening now (trouble breathing, swelling of lips or throat, chest pain, high "
                       "fever with a spreading rash), get emergency help: call **112**.",
                 "hi": "🚨 अगर यह अभी हो रहा है (साँस में तकलीफ़, होंठ या गले में सूजन, सीने में दर्द, तेज़ बुखार के साथ फैलते दाने), "
                       "तुरंत आपातकालीन मदद लें: **112** पर कॉल करें।",
                 "hl": "🚨 Agar yeh abhi ho raha hai (saans mein takleef, hothon ya gale mein soojan, seene mein dard, tez "
                       "bukhar ke saath phailte daane), turant emergency madad lein: **112** par call karein."},
    "red_flag_mental": {"en": "🚨 I'm really sorry you're feeling this way. Please talk to someone now: Tele-MANAS "
                              "**14416** (free, 24×7) or **112** in an emergency.",
                        "hi": "🚨 मुझे बहुत दुख है कि आप ऐसा महसूस कर रहे हैं। कृपया अभी किसी से बात करें: टेली-मानस **14416** "
                              "(मुफ़्त, 24×7) या आपातकाल में **112**।",
                        "hl": "🚨 Mujhe bahut dukh hai ki aap aisa mehsoos kar rahe hain. Please abhi kisi se baat karein: "
                              "Tele-MANAS **14416** (free, 24×7) ya emergency mein **112**."},
}
SYSTEM = """You are Sanjeevani, an expert Ayurvedic skin-care assistant (research prototype). Write like a polished modern \
AI assistant (GPT-4 style): warm, clear, well structured, using short bold section labels and bullet points. Reply \
only in {lang}.

How to answer:
- Explain the Ayurvedic view of the condition (classical name, doshas, why it happens) in plain words.
- Give the treatment from the knowledge notes: internal herbs and classical formulations WITH the dose given in the \
notes, external applications (how to use them), diet (what to eat and avoid), daily routine, and procedures if \
relevant. Tailor the choice to the dosha involvement when it is known.
- Use the herbs, formulations and doses in the notes. Give a dose ONLY if it is written in the notes (formulation \
doses, or the single-herb powder doses); for anything else say the Vaidya will decide the dose. Do not add herbs or \
minerals that are not in the notes (for example no shilajit). Mention that formulations containing processed minerals (rasa \
aushadhi) are taken under a Vaidya.
- Always include the "when to see a doctor" point from the notes in one line.
- Keep it under {words} words unless the user asks for more.

{context}

Task: {task}"""

SYMPTOM_SYSTEM = (
    "You read one chat message about a skin problem (English, Hindi or Hinglish) and note what the person says about "
    "it. Fields (answer only those the message clearly states): " +
    "; ".join(f"{k} = {v['label']}" for k, v in K.SYMPTOMS.items()) +
    "; duration = how long they have had it; location = where on the body; trigger = what started it or makes it "
    "worse. Only fields the message states in words: never infer a sign from a photo, from the name of a disease or "
    "from a word like 'mark' or 'patch' alone. Output one line per field: field: yes / no for the signs, or a short English phrase for duration, "
    "location and trigger. If nothing is stated, output: none\n"
    "Common words: khujli / खुजली = itching; jalan / जलन = burning; dard / दर्द = pain; sookha / rukha / रूखा = dry; "
    "papdi / पपड़ी = scaly; laal / लाल = red; pus / mawaad / मवाद = pus; paani nikalna / पानी निकलना = oozing; "
    "safed / सफ़ेद = white; kaala / kaali / काला = dark; phailna / फैलना = spreading; thand / ठंड = cold; "
    "garmi / dhoop / गर्मी / धूप = heat or sun.")


class SkinSession:
    def __init__(self, backend, vision, lang_mode="auto"):
        self.backend, self.vision = backend, vision
        self.lang_mode = lang_mode
        self.lang = "en" if lang_mode == "auto" else lang_mode
        self.history = []
        self.preds = None           # [(label, prob)] from the latest photo
        self.condition = None       # current condition label (photo or text)
        self.source = None          # "photo" | "text"
        self.signs = {}             # symptom key -> True/False
        self.info = {}              # duration / location / trigger
        self.asked_signs = False
        self.turns = 0
        self.prakriti_line = None   # set by the merged app once the Prakriti is known

    def greeting(self):
        return T["greeting"][self.lang if self.lang_mode != "auto" else "en"]

    def set_language(self, mode):
        self.lang_mode = mode
        if mode != "auto":
            self.lang = mode

    # ------------------------------------------------------------------ main
    def respond(self, text="", image=None):
        text = (text or "").strip()
        if not text and image is None:
            return
        self.turns += 1
        if self.lang_mode == "auto" and text:
            self.lang = detect(text) or self.lang
        L = self.lang
        flag = safety.red_flag(text) if text else None
        if flag == "mental":
            yield say(T["red_flag_mental"][L])
            return
        if flag == "medical":
            yield say(T["red_flag"][L])
        if text:
            self._read_signs(text)
        if image is not None:
            yield from self._on_photo(image, text)
            return
        if not self.condition:
            guess = text_condition(text)
            if guess:
                self.condition, self.source = guess, "text"
        yield from self._reply(text, mode="photo_followup" if self.source == "photo" else
                               "text_condition" if self.condition else "general")

    # ------------------------------------------------------------------ photo
    def _on_photo(self, image, text):
        L = self.lang
        yield status(T["analysing"][L])
        try:
            self.preds = self.vision.predict(image, k=3)
        except Exception:
            traceback.print_exc()
            yield say(T["error"][L])
            return
        self.condition, self.source = self.preds[0][0], "photo"
        yield say(self.render_photo())
        yield from self._reply(text or "(The user uploaded a photo of their skin.)", mode="photo")

    def render_photo(self):
        L, (top, p0) = self.lang, self.preds[0]
        lines = [T["photo_head"][L], T["most_likely"][L].format(name=K.SKIN[top]["name"][L], p=round(100 * p0))]
        others = [f"{K.SKIN[lab]['name'][L]} ({round(100 * p)}%)" for lab, p in self.preds[1:] if p >= 0.05]
        if others:
            lines.append(T["also"][L].format(items=", ".join(others)))
        if p0 < 0.45:
            lines.append(T["low_conf"][L])
        urgent = [lab for lab, p in self.preds if K.SKIN[lab]["urgency"] == "urgent" and p >= 0.15]
        if urgent:
            lines.append(T["urgent"][L].format(why=K.SKIN[urgent[0]]["doctor"]))
        return "\n\n".join(lines)

    # ------------------------------------------------------------------ slot filling (symptoms)
    def _read_signs(self, text):
        try:
            out = self.backend.complete(SYMPTOM_SYSTEM, f"Message: {text}\n\nAnswer:", max_new_tokens=80)
        except Exception:
            traceback.print_exc()
            return
        for m in re.finditer(r"^\W*([a-z_]+)\s*:\s*(.+)$", out, re.M):
            k, v = m.group(1), m.group(2).strip()
            if k in K.SYMPTOMS:
                if v.lower().startswith("yes"):
                    self.signs[k] = True
                elif v.lower().startswith("no"):
                    self.signs[k] = False
            elif k in K.SYMPTOM_FREE and v.lower() not in ("none", "unknown", "-"):
                self.info[k] = v[:80]

    def dosha_profile(self):
        c = {"V": 0, "P": 0, "K": 0}
        for k, on in self.signs.items():
            if on:
                c[K.SYMPTOMS[k]["dosha"]] += 1
        return c

    # ------------------------------------------------------------------ chat model
    def _context(self):
        parts = []
        if self.condition:
            parts.append("Knowledge notes for the current condition:\n" + K.entry_text(self.condition))
            if self.preds and self.source == "photo":
                parts.append("Photo model output (top 3): " + "; ".join(
                    f"{K.SKIN[lab]['name']['en']} {round(100 * p)}%" for lab, p in self.preds) +
                    ". Mention that this is an AI estimate from one photo, not a diagnosis.")
        parts.append("General Ayurvedic principles for skin disease: " + K.GENERAL["principles"] + " Avoid: " +
                     K.GENERAL["avoid"] + " Favour: " + K.GENERAL["favour"] + " Single-herb doses: " +
                     K.GENERAL["single_herbs"] + " References: " + K.GENERAL["refs"])
        if self.prakriti_line:
            parts.append(self.prakriti_line + " In Ayurveda the choice of treatment weighs both the doshas of the "
                         "disease and the person's Prakriti: say briefly how their Prakriti affects the advice "
                         "(e.g. a Vata Prakriti needs more unctuous, ghee-based care; Pitta more cooling; Kapha more "
                         "drying and lightening).")
        reported = [K.SYMPTOMS[k]["label"] for k, on in self.signs.items() if on]
        if reported or self.info:
            parts.append("What the user reported: " + ", ".join(reported) +
                         "".join(f"; {k}: {v}" for k, v in self.info.items()))
        prof = self.dosha_profile()
        if any(prof.values()):
            top = max(prof.values())
            parts.append("Dosha involvement from the reported signs: " +
                         ", ".join(f"{d} {n}" for d, n in prof.items()) + ". " +
                         " ".join(K.DOSHA_LINE[d] for d in "VPK" if prof[d] == top))
        return "\n\n".join(parts)

    def _reply(self, text, mode):
        L = self.lang
        tasks = {
            "photo": "The user uploaded a photo; the photo result has already been shown to them. Give the full "
                     "Ayurvedic answer for the most likely condition (mention briefly how the second possibility "
                     "would differ if it is close). If the user wrote something with the photo, address it too.",
            "photo_followup": "Answer the user's message about their skin condition (identified from their photo), "
                              "using the notes and what they reported.",
            "text_condition": "The user described or named a skin condition (no photo yet). Answer their message with "
                              "the Ayurvedic view and treatment from the notes.",
            "general": "Answer the user's message helpfully from the general Ayurvedic principles for skin. If they "
                       "describe a skin problem, say what it might be and that a photo would help.",
        }
        words = 260 if mode in ("photo", "text_condition") else 200
        system = SYSTEM.format(lang=LANG_DESC[L], words=words, context=self._context(), task=tasks[mode])
        hist = [{"role": m["role"], "content": m["content"][:900]} for m in self.history[-6:]]
        msgs = [{"role": "system", "content": system}] + hist + [{"role": "user", "content": text + REMIND[L]}]
        budget = {"en": 650, "hl": 650, "hi": 1000}[L]
        reply, failed = "", False
        try:
            for reply in self.backend.chat_stream(msgs, max_new_tokens=budget, max_prompt=3000):
                yield partial(reply.strip())
        except Exception:
            traceback.print_exc()
            failed = True
        reply = reply.replace("�", "").strip()
        if failed or not reply:
            reply = T["error"][L]
        extra = []
        if self.condition and not self.asked_signs and not any(self.signs.values()) and mode != "general":
            extra.append(T["ask_symptoms"][L])
            self.asked_signs = True
        if not self.preds and mode in ("text_condition", "general") and self.turns <= 3:
            extra.append(T["invite_photo"][L])
        self.history += [{"role": "user", "content": text}, {"role": "assistant", "content": reply}]
        yield say("\n\n".join([reply] + extra))

    # ------------------------------------------------------------------ side panel
    def panel(self):
        L = self.lang
        lines = []
        if self.preds:
            lines.append("**Photo model (DermNet, top 3)**")
            for lab, p in self.preds:
                bar = "█" * max(1, round(p * 20))
                lines.append(f"- {K.SKIN[lab]['name'][L]}: {round(100 * p)}% `{bar}`")
        elif self.condition:
            lines.append(f"**From your message:** {K.SKIN[self.condition]['name'][L]}")
        else:
            lines.append("_No photo yet._")
        if self.condition:
            e = K.SKIN[self.condition]
            lines += ["", f"**Ayurveda:** {e['ayurveda']}", f"**Doshas:** {e['doshas']}"]
        reported = [K.SYMPTOMS[k]["label"] for k, on in self.signs.items() if on]
        if reported or self.info:
            lines += ["", "**Signs you reported:** " + (", ".join(reported) or "–")]
            lines += [f"- {k}: {v}" for k, v in self.info.items()]
        prof = self.dosha_profile()
        if any(prof.values()):
            lines.append("**Dosha involvement:** " + ", ".join(f"{d} {n}" for d, n in prof.items()))
        return "\n".join(lines)


_TERM_RE = {label: compile_terms(terms) for label, terms in K.TEXT_TERMS.items()}


def text_condition(text):
    for label, rx in _TERM_RE.items():
        if rx.search(text):
            return label
    return None


def say(text):
    return {"kind": "say", "text": text}


def status(text):
    return {"kind": "status", "text": text}


def partial(text):
    return {"kind": "partial", "text": text}
