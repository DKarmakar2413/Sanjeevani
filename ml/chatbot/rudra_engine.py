"""Sanjeevani: one chat that combines the Prakriti / lifestyle assistant (engine.py) and the skin assistant
(skin_engine.py), sharing one Qwen3-8B.

Routing, per message:
  * a photo, at any time -> skin (DermNet classifier + Ayurvedic skin knowledge base);
  * text naming or describing a skin problem -> skin, unless it is a plain answer to a pending Prakriti question
    (e.g. "my skin is oily with some pimples" answering "What is your skin like?");
  * everything else -> Prakriti / lifestyle chat, whose slot filling runs the Prakriti questionnaire;
  * when both threads are open (a skin problem being discussed and a Prakriti question pending), the plain model
    decides which one the message continues.
The Prakriti questions are optional: if the conversation opens with a skin problem, Sanjeevani answers it and then offers
the questions. Once the Prakriti is known, skin answers take it into account.
Herbs: skin answers give herbs and formulations with the knowledge base's doses; elsewhere herbs may be named but
doses are left to a Vaidya. Emergency messages (112, Tele-MANAS) stay in both.
"""
import re

import safety
import slots as S
from engine import Session
from lang import compile_terms, detect
from skin_engine import SkinSession, partial, say, status, text_condition  # noqa: F401

SKIN_PROBLEM = compile_terms([
    "rash", "rashes", "itch", "itching", "itchy", "patch", "patches", "spots", "blister", "blisters", "lesion",
    "skin problem", "skin disease", "skin infection", "allergy", "bumps", "lump", "scalp", "dandruff",
    "khujli", "daag", "daane", "dane", "chakatte", "phunsi", "phode", "jalan", "rash ho", "infection",
    "खुजली", "दाग", "दाने", "चकत्ते", "फुंसी", "फोड़े", "छाले", "त्वचा रोग", "चर्म रोग", "रूसी",
])
T = {
    "greeting": {
        "en": "Namaste! I'm **Sanjeevani**, your Ayurvedic guide. I can:\n"
              "- 📷 look at a **photo of a skin problem** (attach it any time) and explain the Ayurvedic treatment;\n"
              "- 🌿 find your **Prakriti** (body type) through a few questions and personalise diet and daily routine;\n"
              "- answer anything about food, sleep, stress, seasons or herbs.\n\n"
              "Write in English, हिन्दी or Hinglish. How can I help?",
        "hi": "नमस्ते! मैं **संजीवनी** हूँ, आपका आयुर्वेदिक मार्गदर्शक। मैं:\n"
              "- 📷 **त्वचा की समस्या की फ़ोटो** देखकर (कभी भी लगाएँ) आयुर्वेदिक उपचार बता सकता हूँ;\n"
              "- 🌿 कुछ सवालों से आपकी **प्रकृति** जानकर आहार और दिनचर्या व्यक्तिगत बना सकता हूँ;\n"
              "- भोजन, नींद, तनाव, मौसम या जड़ी-बूटियों के बारे में कुछ भी बता सकता हूँ।\n\nबताइए, कैसे मदद करूँ?",
        "hl": "Namaste! Main **Sanjeevani** hoon, aapka Ayurvedic guide. Main:\n"
              "- 📷 **skin problem ki photo** dekh kar (kabhi bhi lagayein) Ayurvedic ilaaj bata sakta hoon;\n"
              "- 🌿 kuch sawaalon se aapki **Prakriti** jaan kar diet aur routine personal bana sakta hoon;\n"
              "- khaana, neend, stress, mausam ya jadi-booti ke baare mein kuch bhi bata sakta hoon.\n\n"
              "Bataiye, kaise madad karun?",
    },
    "offer": {
        "en": "💡 Ayurveda also tailors skin treatment to your **Prakriti** (body type). For more personal advice, answer "
              "a few quick questions, or just keep asking about your skin.",
        "hi": "💡 आयुर्वेद त्वचा का उपचार आपकी **प्रकृति** के अनुसार भी चुनता है। और व्यक्तिगत सलाह के लिए कुछ छोटे सवालों के "
              "जवाब दें, या बस अपनी त्वचा के बारे में पूछते रहें।",
        "hl": "💡 Ayurveda skin ka ilaaj aapki **Prakriti** ke hisaab se bhi chunta hai. Aur personal advice ke liye kuch "
              "chhote sawaalon ke jawab dein, ya bas apni skin ke baare mein poochte rahein.",
    },
    "resume": {
        "en": "_Whenever you're ready, we can continue with your Prakriti:_ {q}",
        "hi": "_जब आप तैयार हों, प्रकृति के सवाल जारी रखें:_ {q}",
        "hl": "_Jab aap ready hon, Prakriti ke sawaal continue karein:_ {q}",
    },
}
ROUTER = ("A user is chatting with an Ayurvedic assistant that has two open threads: A = the user's skin problem "
          "({cond}); B = general questions about the user's body, habits and lifestyle (the last one was: {q}). Decide "
          "which thread the user's message continues. The message may be in English, Hindi or Hinglish. Reply with A "
          "or B only.")


class RudraSession:
    def __init__(self, backend, vision, lang_mode="auto", today=None):
        self.backend = backend
        self.p = Session(backend, lang_mode=lang_mode, today=today, allow_herbs=True)
        self.s = SkinSession(backend, vision, lang_mode=lang_mode)
        self.lang_mode = lang_mode
        self.lang = "en" if lang_mode == "auto" else lang_mode
        self.last = None      # thread of the previous reply: "skin" | "prakriti"
        self.offered = False
        self.resumed = None
        self.turns = 0

    def greeting(self):
        return T["greeting"][self.lang if self.lang_mode != "auto" else "en"]

    def set_language(self, mode):
        self.lang_mode = mode
        self.p.set_language(mode)
        self.s.set_language(mode)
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
        for e in (self.p, self.s):  # one language for the whole chat
            e.lang = self.lang
        route = self._route(text, image)
        if route == "skin":
            yield from self._skin(text, image)
        else:
            had_result = self.p.result is not None
            if self.p.turns == 0 and self.s.turns:  # Prakriti thread starting after a skin chat: no second intro
                self.p.turns = 1
            yield from self.p.respond(text)
            if self.p.result and not had_result:
                self.s.prakriti_line = "The user's Prakriti (from the questionnaire): " + self.p._prakriti_line()
        self.last = route

    def _skin(self, text, image):
        L = self.lang
        yield from self.s.respond(text, image=image)
        p = self.p
        if p.result is not None:
            return
        pending = p.slots.target
        if pending is None and p.turns == 0 and not self.offered:  # offer the Prakriti questions once
            self.offered = True
            nxt = p.slots.next_target()
            p.turns = 1
            yield say(T["offer"][L] + "\n\n" + p._ask(nxt))
        elif pending is not None and self.resumed != pending:  # remind once per pending question
            self.resumed = pending
            yield say(T["resume"][L].format(q=p._question_text(pending)))

    def _route(self, text, image):
        if image is not None:
            return "skin"
        p, s = self.p, self.s
        pending = p.stage == "interview" and p.slots.target is not None
        disease = bool(text_condition(text))
        skinny = disease or bool(SKIN_PROBLEM.search(text))
        asks = "?" in text or "？" in text or safety.is_request(text)
        if pending:
            if skinny and (asks or self.last == "skin"):
                return "skin"                        # a skin-problem question, or symptoms right after a skin reply
            found = self._read_prakriti(text)
            if found:
                return "prakriti"                    # it answers the pending Prakriti question
            if s.condition and self.last == "skin":
                return "skin"                        # e.g. "it itches, for 2 months": the skin thread
            return "prakriti"
        if skinny:
            return "skin"
        if s.condition and self.last == "skin":
            return self._ask_router(text)            # a follow-up on the skin problem, or a new topic?
        return "prakriti"

    def _read_prakriti(self, text):
        """Read the message for the pending Prakriti question's slots (the result is reused by the engine)."""
        p = self.p
        gi, fields, kind = p.slots.target
        q_en = S.QUESTIONS_EN[gi] if kind == "topic" else "; ".join(fields)
        try:
            found = self.backend.extract_slots([(text, q_en, fields)])[0]
        except Exception:
            return {}
        p._prefound = (text, found)
        return {f: v for f, v in found.items() if f in fields}

    def _ask_router(self, text):
        from skin_kb import SKIN
        p, s = self.p, self.s
        q = p._question_text(p.slots.target) if p.slots.target else "(none; general lifestyle chat)"
        cond = SKIN[s.condition]["name"]["en"] if s.condition else "a skin problem"
        try:
            out = self.backend.complete(ROUTER.format(cond=cond, q=re.sub(r"\*", "", q)),
                                        f"User's message: {text}\n\nThread:", max_new_tokens=3)
        except Exception:
            return "skin" if self.last == "skin" else "prakriti"
        return "skin" if out.strip().upper().startswith("A") else "prakriti"

    # ------------------------------------------------------------------ side panel
    def panel(self):
        p_head, p_detail = self.p.panel()
        return "#### 📷 Skin\n" + self.s.panel() + "\n\n#### 🌿 Prakriti\n" + p_head, p_detail
