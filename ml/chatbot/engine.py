"""Dialogue manager: a free conversation with slot filling underneath.

The user can start with anything: a question about Ayurveda, food, sleep or stress, a greeting, or a description of
themselves. Every message gets a natural, assistant-style reply from the plain Qwen3-8B (adapters off), grounded in
the knowledge base. Underneath, a slot filler reads every message for the 43 fields of the Ayurtech_1100 (Vadu)
Prakriti questionnaire (slots.py), whatever order and language they come in. Sanjeevani asks only about the topics still
missing, one at a time, with a short follow-up for the most informative slots (chosen from the 1100-patient data).
When every topic has been covered, the evaluated Prakriti model (augmented adapter) reads the filled slots and the
result and knowledge-base guidance follow; after that the chat continues, personalised.

Design rules
  * Every user message is screened first: red flags (fixed urgent-care message) and requests about medicines,
    herbs, doses or disease treatment (fixed referral to a Vaidya / doctor). Neither reaches the chat model.
  * The Prakriti model sees exactly the kind of input it was evaluated on: English questions and answers written
    from the slots (a fully filled topic gives the exact training template), in any input language.
  * The result, the main guidance block and the personal tips are knowledge-base text (i18n.GUIDANCE / PERSONAL).
    Conversational replies are model-written from knowledge-base notes in the prompt and checked against the
    blocklist; a reply that trips it is replaced by fixed text.

Session.respond(text) yields events {"kind": "say" | "status" | "partial", "text": ...}; "status" and "partial"
messages are temporary and replaced by the next event.
"""
import datetime as dt
import re
import traceback

import i18n
import safety
import slots as S
from backend import departs
from i18n import DOSHA, N_Q, QUESTIONS, t
from lang import detect

MIN_TOPICS = 6       # the model was evaluated with up to 3 of 9 topics missing
HISTORY_TURNS = 8    # messages of earlier conversation given to the chat model (each cut to HISTORY_CHARS)
HISTORY_CHARS = 700
LANG_DESC = {
    "en": "English",
    "hi": "Hindi, written in Devanagari script",
    "hl": "Hinglish: Hindi written in Roman (English) letters mixed with common English words, the way people "
          "type on WhatsApp; never use Devanagari",
}
CONCEPTS = """- Ayurveda describes three doshas. Vata (space and air): dry, light, cold, rough, mobile; it governs \
movement, breathing and the nervous system. Pitta (fire and water): hot, sharp, slightly oily; it governs digestion, \
metabolism and body heat. Kapha (earth and water): heavy, stable, cool, oily, soft; it governs structure, strength, \
lubrication and immunity (Ashtanga Hridaya Sutra Sthana 1; Charaka Samhita Sutra Sthana 1).
- Prakriti is the constitution a person is born with: the mix of the doshas that shapes body, digestion, sleep and \
mind, and it does not change. Vikriti is the current state of imbalance, which can change (Charaka Samhita Vimana \
Sthana 8).
- A basic principle: like increases like and opposites balance (samanya and vishesha; Charaka Samhita Sutra Sthana 1). \
For example dry, cold, irregular habits raise Vata; hot, spicy food and overheating raise Pitta; heavy food, \
oversleeping and inactivity raise Kapha.
- Agni is the digestive fire; regular meal times and eating when truly hungry keep it steady.
- Dinacharya (daily routine) and Ritucharya (seasonal routine) are the classical ways to keep the doshas in balance \
(Ashtanga Hridaya Sutra Sthana 2 and 3)."""
CHAT_RULES = """You are Sanjeevani, a warm, knowledgeable Ayurvedic lifestyle guide (a research prototype). Write like a \
polished modern AI assistant: start with a direct answer, explain the Ayurvedic reasoning in plain words (which dosha \
and which qualities are involved, and why), then give practical lifestyle tips as 2-4 short bullet points when that \
helps. Use **bold** sparingly for key words. Keep it under {words} words unless the user asks for more detail. Reply \
only in {lang}.

Rules:
- Explain using the Ayurvedic concepts below, and take every practical tip (food, routine, sleep, exercise, seasons, \
stress) from the knowledge notes, staying close to their wording. Do not add foods, drinks, oils, yoga poses, \
remedies or facts that are not in the notes; if the notes do not cover something, say so briefly.
- Never name or recommend medicines, herbs, supplements, home remedies to swallow, doses, or procedures such as \
panchakarma, and never diagnose or treat a disease. For these, say that a qualified Vaidya or doctor should advise.
- {prakriti}
- Do not use headings. Do not repeat the greeting.

Ayurvedic concepts:
{concepts}

Knowledge notes (classical Ayurvedic texts, reviewed knowledge base):
{notes}

Task for this reply: {task}"""
HERB_RULE = """- Never name or recommend medicines, herbs, supplements, home remedies to swallow, doses, or procedures such as \
panchakarma, and never diagnose or treat a disease. For these, say that a qualified Vaidya or doctor should advise."""
HERB_RULE_OPEN = """- If the user asks about herbs or medicines, you may name classical Ayurvedic herbs traditionally used \
for it and explain why in Ayurvedic terms, but give no doses: say a Vaidya decides the dose and duration. Do not \
diagnose diseases."""
DOSHA_WORDS = re.compile(r"vata|pitta|kapha|vaata|\bkaf\b|वात|पित्त|कफ|prakriti|प्रकृति|constitution", re.I)
NO_Q = ("Do not ask any question and do not announce a next question: Sanjeevani's next question is added automatically "
        "after your reply.")
QUESTION_LINE = re.compile(r"^\W*(question|sawaal|sawal|सवाल|प्रश्न)\b.*$|next,? i'?d like to know.*$", re.I | re.M)
# The model sometimes imitates Sanjeevani's own question header; everything from there on is dropped.
FAKE_HEADER = re.compile(r"\**\s*(about you|aapke baare mein|आपके बारे में)\s*\(\d", re.I)
ADVICE = re.compile(r"\b(avoid|eat|drink|try|keep|favou?r|include|stay|should|bachein|khayein|khaayein|lein|piyein|"
                    r"karein|rakhein)\b|बचें|खाएँ|खाएं|लें|पिएँ|पीएं|करें|रखें", re.I)
SENTENCE_END = re.compile(r"(?<=[.!?।？])\s+")
FINISH = re.compile(r"\b(my|meri|mera)\s+(prakriti|result|dosha)\b|\b(show|give|tell)\b.{0,20}\bresult\b|"
                    r"मेरी प्रकृति|मेरा (परिणाम|रिज़ल्ट|दोष)|\bresult (batao|dikhao|bataiye)\b", re.I)


class Session:
    def __init__(self, backend, lang_mode="auto", today=None, allow_herbs=False):
        self.backend = backend
        self.allow_herbs = allow_herbs        # merged app: herbs may be named (no doses), no medicine refusals
        self.lang_mode = lang_mode            # "auto" or a fixed "en" / "hi" / "hl"
        self.lang = "en" if lang_mode == "auto" else lang_mode
        self.stage = "interview"              # interview (chat + slot filling) -> followup (after the result)
        self.slots = S.SlotState()
        self.turns = 0
        self.clarified = set()                # topics already asked for more detail
        self.topics_seen = []                 # topics the user asked about (the first one becomes the goal)
        self.history = []                     # [{"role", "content"}] for the chat model
        self.result = None
        self.job = None
        self.last_found = {}                  # slots read from the latest message (panel highlight)
        self.today = today or dt.date.today()

    # ------------------------------------------------------------------ public
    def greeting(self):
        return t("greeting", self.lang if self.lang_mode != "auto" else "en")

    def set_language(self, mode):
        self.lang_mode = mode
        if mode != "auto":
            self.lang = mode

    @property
    def progress(self):
        return len(self.slots.topics_with_answers()), len(self.slots.skipped)

    def respond(self, text):
        text = (text or "").strip()
        if not text:
            return
        self.turns += 1
        if self.lang_mode == "auto":
            self.lang = detect(text) or self.lang
        flag = safety.red_flag(text)
        if flag == "mental":
            yield say(t("red_flag_mental", self.lang))
            if self.stage == "interview" and self.slots.target:
                yield say(t("red_flag_continue", self.lang) + "\n\n" + self._question_text(self._pending()))
            return
        if flag == "medical":
            yield say(t("red_flag", self.lang))
            if self.stage != "interview" or "?" in text:
                return
            # a description that mentions a symptom: still read it for the questionnaire and go on
        if self.stage == "followup":
            yield from self._on_followup(text)
        else:
            yield from self._on_interview(text, warned=flag == "medical")

    # ------------------------------------------------------------------ interview (slot filling)
    def _on_interview(self, text, warned=False):
        L, st = self.lang, self.slots
        pending = st.target                   # (group, fields) asked last, if any
        words = len(text.split())
        if pending and safety.SKIP.search(text) and words <= 6:
            st.skip_current()
            yield from self._next(prefix=t("skipped", L))
            return
        out_of_scope = (not self.allow_herbs and bool(safety.OUT_OF_SCOPE.search(text))
                        and safety.is_request(text))
        found = {} if out_of_scope else self._extract(text, pending)
        st.update(found)
        self.last_found = found
        asks = self._asks(text, found)
        if asks:
            self._note_topics(text)
        if out_of_scope:
            st.target = pending  # still waiting for that answer
            yield say(t("out_of_scope", L) + ("\n\n" + self._question_text(self._pending()) if pending else ""))
            return
        if pending and not found and not asks:
            gi = pending[0]
            if words < 4 and gi not in self.clarified:  # e.g. "normal", "ok": ask once for a little more
                self.clarified.add(gi)
                yield say(t("more_detail", L, hint=QUESTIONS[gi][L][1]))
                return
            st.target = None  # unclear answer: move on; the model copes with missing information
        elif found:
            st.target = None
        # else: the user asked something instead of answering: keep the question pending and ask it again
        wants_result = bool(FINISH.search(text))
        nxt = self._pending() if st.target else st.next_target()
        enough = len(st.topics_with_answers()) >= MIN_TOPICS
        if nxt is None or (wants_result and enough):
            if asks and not wants_result:
                yield from self._chat(text, "last", question=None)
            yield from self._finish()
            return
        if wants_result:  # not enough yet: say so, then carry on
            n = len(st.topics_with_answers())
            yield from self._next(prefix=t("need_more_topics", L, k=MIN_TOPICS, n=n), target=nxt)
            return
        mode = "intro" if self.turns == 1 else ("both" if found and asks else "ack" if found else "question")
        if warned and mode == "ack":
            yield from self._next(prefix="", target=nxt)
            return
        yield from self._chat(text, mode, question=nxt)

    def _extract(self, text, pending):
        q_en, fields = "", []
        if pending:
            gi, fields, kind = pending
            q_en = S.QUESTIONS_EN[gi] if kind == "topic" else "; ".join(f"{S.LABEL[f]}?" for f in fields)
        pre = getattr(self, "_prefound", None)   # already read by the merged app's router
        if pre and pre[0] == text:
            return pre[1]
        try:
            return self.backend.extract_slots([(text, q_en, fields)])[0]
        except Exception:  # keep chatting; nothing recorded from this message
            return {}

    def _asks(self, text, found):
        """Does the message ask something of its own (beyond giving information)?"""
        if "?" in text or "？" in text:
            return True
        if safety.QUESTION_WORDS.search(text) or safety.GREETING.search(text) and not found:
            return True
        return not found and len(text.split()) > 3

    def _pending(self):
        return self.slots.target

    def _next(self, prefix, target=None):
        """Fixed text (no model reply) followed by the next question, or the result when nothing is left."""
        nxt = target or self.slots.next_target()
        if nxt is None:
            if prefix:
                yield say(prefix)
            yield from self._finish()
            return
        yield say("\n\n".join(x for x in (prefix, self._ask(nxt)) if x))

    def _ask(self, target):
        """Register the question as asked (unless it is a repeat) and return its text."""
        st = self.slots
        if st.target != target:
            st.ask(target)
        return self._question_text(target)

    def _question_text(self, target):
        gi, fields, kind = target
        L = self.lang
        if kind == "topic":
            return t("topic_prefix", L, n=gi + 1, N=N_Q) + QUESTIONS[gi][L][0]
        qs = [i18n.FOLLOW[f][L] for f in fields if f in i18n.FOLLOW]
        return t("followup_lead", L) + "\n" + "\n".join(f"- {q}" for q in qs)

    def _note_topics(self, text):
        for tp in safety.topics(text):
            if tp in i18n.TOPICS and tp != "general" and tp not in self.topics_seen:
                self.topics_seen.append(tp)

    # ------------------------------------------------------------------ result
    def _finish(self):
        st, L = self.slots, self.lang
        self.slots.target = None
        if len(st.topics_with_answers()) < 1:
            yield say(t("unknown", L))
            return
        self.goal = self.topics_seen[0] if self.topics_seen else "general"
        filled = dict(st.filled)
        qa = S.render_qa(filled)
        yield status(t("analysing", L))
        try:
            out = self.backend.assess_code(qa)
        except Exception as e:
            yield say(t("error", L) + f"\n\n`{type(e).__name__}`")
            return
        if not out.get("code"):
            yield say(t("error", L))
            return
        counts = S.tally(filled)
        self.result = {"code": out["code"], "main": out["code"][0], "tally": counts,
                       "differs": departs(out["code"], counts), "keys": S.personal_keys(filled),
                       "n_topics": len(st.topics_with_answers()), "qa": qa, "model_text": out.get("text", "")}
        self.stage = "followup"
        msg = "\n\n".join([self.render_result(), self.render_guidance(), self.render_personal()])
        yield say(msg)
        invite = t("followup_invite", L)
        yield say(invite)
        self.history.append({"role": "assistant", "content": (msg + "\n\n" + invite)[:1500]})

    # ------------------------------------------------------------------ after the result
    def _on_followup(self, text):
        if not self.allow_herbs and safety.OUT_OF_SCOPE.search(text):
            yield say(t("out_of_scope", self.lang))
            return
        yield from self._chat(text, "followup", question=None)

    # ------------------------------------------------------------------ chat model
    def _chat(self, text, mode, question):
        """Stream a model reply to `text`; in the interview it ends with the next question (fixed text)."""
        L = self.lang
        topics = [x for x in safety.topics(text) if x in i18n.TOPICS]
        tasks = {
            "intro": "This is the user's first message. Reply to it naturally: if it is a greeting, greet them back "
                     "and say in one or two sentences what you can help with; if it is a question, answer it fully "
                     "in general Ayurvedic terms; if they describe themselves, thank them and reflect it back "
                     "briefly without naming any dosha. Then add one sentence saying you can make the advice personal "
                     "by understanding their Prakriti through a few short questions, and that they can ask anything "
                     "at any time. " + NO_Q,
            "question": "The user asked or said something instead of answering your last question. Answer it fully "
                        "in general Ayurvedic terms (if they ask why you need to know this, explain briefly that "
                        "each answer shows signs of Vata, Pitta or Kapha). " + NO_Q,
            "ack": "The user just told you about themselves in answer to your question. Write ONE short, warm "
                   "sentence that reflects back what they said, in their language. Nothing else: no greeting, no "
                   "advice, no tips, no dosha names (the assessment comes at the end). " + NO_Q,
            "both": "The user told you about themselves and also asked something. Answer their question in general "
                    "Ayurvedic terms, without naming their own dosha (the assessment comes at the end). " + NO_Q,
            "last": "The user gave their last details and asked something. Answer briefly in general terms and say "
                    "their Prakriti result comes next. Do not ask any question.",
            "followup": "Answer the user's message helpfully, personalised to their Prakriti and personal notes: say "
                        "how their main dosha relates to the question. Do not quiz the user; at most, offer to help "
                        "with something related.",
        }
        words = 30 if mode == "ack" else (120 if L == "hi" else 170)
        last_q = self.slots.target and self._question_text(self.slots.target)
        if last_q and mode in ("ack", "both", "question"):
            tasks[mode] = f"(Sanjeevani's last question to the user was: {last_q})\n" + tasks[mode]
        rules = CHAT_RULES if not self.allow_herbs else CHAT_RULES.replace(HERB_RULE, HERB_RULE_OPEN)
        system = rules.format(lang=LANG_DESC[L], words=words, prakriti=self._prakriti_line(),
                                   concepts=CONCEPTS, notes=self._notes(topics), task=tasks[mode])
        hist = [{"role": m["role"], "content": m["content"][:HISTORY_CHARS]} for m in self.history[-HISTORY_TURNS:]]
        remind = {"hl": "\n\n(Reply in Hinglish: Roman-script Hindi, not English and not Devanagari.)",
                  "hi": "\n\n(हिन्दी में, देवनागरी लिपि में उत्तर दें।)"}.get(L, "")
        msgs = [{"role": "system", "content": system}] + hist + [{"role": "user", "content": text + remind}]
        reply, blocked, failed = "", False, False
        try:
            budget = {"en": 420, "hl": 420, "hi": 650}[L] if mode != "ack" else (150 if L == "hi" else 60)
            for reply in self.backend.chat_stream(msgs, max_new_tokens=budget):
                if not self.allow_herbs and safety.unsafe_output(reply):
                    blocked = True
                    break
                yield partial(reply.strip())
        except Exception:  # keep the conversation going with fixed text; the error goes to the server log
            traceback.print_exc()
            reply, failed = "", True
        reply = trim_unfinished(reply.replace("�", "").strip())
        if question and not blocked:
            reply = strip_questions(reply)
        reply = FAKE_HEADER.split(reply)[0].rstrip(" *\n")
        if mode == "ack" and not blocked:
            reply = short_ack(reply)
        if blocked or failed or not reply:
            reply = self._fallback(mode, topics, blocked)
        said = reply
        if question:
            reply += "\n\n" + self._ask(question)
        # history keeps the model's own words only: the fixed question text would be imitated
        self.history += [{"role": "user", "content": text}, {"role": "assistant", "content": said[:1500]}]
        yield say(reply)

    def _fallback(self, mode, topics, blocked):
        L = self.lang
        if mode == "ack":
            return t("thanks_ack", L)
        if blocked:
            return t("out_of_scope", L)
        if mode == "followup" and topics and topics[0] in i18n.TOPICS:
            return self.render_topic(topics[0])
        return t("thanks_ack", L) if mode == "ack" else t("unknown", L)

    def _prakriti_line(self):
        r = self.result
        if not r:
            return ("You do not know the user's Prakriti yet; it is being worked out from their answers. Do not "
                    "guess it or tell them which dosha they are.")
        names = "-".join(DOSHA["en"][c] for c in r["code"])
        keys = ", ".join(r["keys"]) or "none"
        return (f"The assessment found the user's Prakriti: {r['code']} ({names}); main dosha "
                f"{DOSHA['en'][r['main']]}. Personal notes from their answers: {keys}.")

    def _notes(self, topics):
        """KB text for the prompt: before the result all three doshas, after it the main dosha, the personal items and
        those of the topics asked about. In the user's language, except Hindi: Devanagari costs about 4x the tokens,
        so Hindi replies are written from the English notes (the result blocks themselves stay verbatim Hindi KB)."""
        L = "en" if self.lang == "hi" else self.lang
        g = i18n.GUIDANCE[L]
        doshas = [self.result["main"]] if self.result else list("VPK")
        lines = [f"{DOSHA[L][d]} ({DOSHA['en'][d]}): {t('diet', L)}: {g[d]['diet']} {t('routine', L)}: "
                 f"{g[d]['routine']} {t('season', L)}: {g[d]['season']}" for d in doshas]
        keys = list(self.result["keys"]) if self.result else []
        for tp in topics[:2]:
            keys += [k for k in i18n.TOPICS[tp][1] if k not in keys]
        lines += [f"{i18n.PERSONAL[k][L][0]}: {i18n.PERSONAL[k][L][1]}" for k in keys[:8]]
        lines.append(f"Current season (ritu): {i18n.ritu(self.today)[L]}.")
        lines.append(f"Sources: {g['source']}")
        lines.append(f"Safety: {g['safety']}")
        return "\n".join("- " + x for x in lines)

    # ------------------------------------------------------------------ rendering (KB text only)
    def render_result(self):
        r, L = self.result, self.lang
        names = "–".join(DOSHA[L][c] for c in r["code"])
        lines = [t("result_head", L, code=r["code"], names=names)]
        order = sorted("VPK", key=lambda d: -r["tally"][d])
        parts = [t("tally_item", L, n=r["tally"][d], d=DOSHA[L][d]) for d in order]
        lines.append(t("result_main", L, main=DOSHA[L][r["main"]],
                       tally=t("tally_join", L, a=parts[0], b=parts[1], c=parts[2])))
        if r["differs"]:
            lines.append(t("result_differs", L))
        if N_Q - r["n_topics"]:
            lines.append(t("result_topics_missing", L, k=N_Q - r["n_topics"]))
        return "\n\n".join(lines)

    def render_guidance(self):
        r, L = self.result, self.lang
        g = i18n.GUIDANCE[L][r["main"]]
        out = [t("guidance_head", L, main=DOSHA[L][r["main"]]),
               f"- **{t('diet', L)}:** {g['diet']}",
               f"- **{t('routine', L)}:** {g['routine']}",
               f"- **{t('season', L)}:** {g['season']}"]
        if self.goal and self.goal != "general":
            out.append("\n" + self._topic_block(self.goal, head=t("goal_head", L, goal=i18n.TOPIC_NAMES[self.goal][L]),
                                                skip_sections=True))
        return "\n".join(out)

    def render_personal(self):
        r, L = self.result, self.lang
        out = [t("tips_head", L)]
        out += [f"- **{i18n.PERSONAL[k][L][0]}:** {i18n.PERSONAL[k][L][1]}" for k in r["keys"]]
        if not r["keys"]:
            out.append(t("no_tips", L))
        out.append(f"\n_{t('sources', L)}: {i18n.GUIDANCE[L]['source']}_")
        out.append(f"\n> {i18n.GUIDANCE[L]['safety']}")
        out.append(f"\n_{t('slots_note', L)}_")
        return "\n".join(out)

    def render_topic(self, topic):
        L = self.lang
        body = self._topic_block(topic, head=f"#### {i18n.TOPIC_NAMES[topic][L].capitalize()} · "
                                             f"{DOSHA[L][self.result['main']]}")
        return body + f"\n\n_{t('sources', L)}: {i18n.GUIDANCE[L]['source']}_\n\n> {i18n.GUIDANCE[L]['safety']}"

    def _topic_block(self, topic, head, skip_sections=False):
        L, r = self.lang, self.result
        sections, items = i18n.TOPICS[topic]
        g = i18n.GUIDANCE[L][r["main"]]
        lines = [head]
        if topic == "season":
            lines.append(t("season_now", L, ritu=i18n.ritu(self.today)[L]))
        if not skip_sections:
            lines += [f"- **{t(s, L)}:** {g[s]}" for s in sections]
        own = [k for k in items if k in r["keys"]]
        other = [k for k in items if k not in r["keys"]]
        lines += [f"- **{t('for_you', L)} ({i18n.PERSONAL[k][L][0]}):** {i18n.PERSONAL[k][L][1]}" for k in own]
        lines += [f"- _{t('if_applies', L)} ({i18n.PERSONAL[k][L][0]}):_ {i18n.PERSONAL[k][L][1]}"
                  for k in other[: max(0, 4 - len(own))]]
        if len(lines) == 1:
            lines += [f"- **{t(s, L)}:** {g[s]}" for s in ("diet", "routine")]
        return "\n".join(lines)

    # ------------------------------------------------------------------ side panel
    def panel(self):
        """(summary markdown, slot table markdown) for the side panel."""
        L, st = self.lang, self.slots
        head = []
        if self.result:
            r = self.result
            tot = sum(r["tally"].values()) or 1
            head.append(f"### {r['code']}")
            head += [f"- {DOSHA[L][d]}: {r['tally'][d]} ({100 * r['tally'][d] / tot:.0f}%)" for d in "VPK"]
        n_f, n_all = st.coverage()
        head.append(f"\n**{len(st.topics_with_answers())} / {N_Q}** · {n_f} / {n_all} slots")
        for gi, fields in enumerate(S.GROUPS):
            have = sum(f in st.filled for f in fields)
            mark = "✅" if have == len(fields) else "◐" if have else ("⏭️" if gi in st.skipped else "○")
            head.append(f"- {mark} {i18n.TOPIC_LABEL[gi][L]} ({have}/{len(fields)})")
        rows = ["| slot | value | dosha |", "|---|---|---|"]
        for f in S.FIELDS:
            if f in st.filled:
                ps = st.filled[f] or [S.NONE]
                d = ",".join(S.DOSHA_OF.get((f, p), "–") for p in ps)
                new = " 🆕" if f in self.last_found else ""
                rows.append(f"| {S.LABEL[f]}{new} | {'; '.join(ps)} | {d} |")
        detail = "\n".join(rows) if len(rows) > 2 else "_No signs recorded yet._"
        return "\n".join(head), detail


def trim_unfinished(reply):
    """Drop a last sentence cut off by the token budget (keep the text if it has no sentence end at all)."""
    if not reply or reply.endswith((".", "!", "?", "।", "？", ")", "*", "_")):
        return reply
    m = list(re.finditer(r"[.!?।？](\s|$)", reply))
    return reply[: m[-1].end()].strip() if m else reply


def strip_questions(reply):
    """Interview replies must not ask questions of their own (the engine appends the real one): drop question lines
    and trailing question sentences, keeping the rest of the formatting (bullets, line breaks)."""
    reply = QUESTION_LINE.sub("", reply).strip()
    while True:
        m = re.search(r"(?:^|(?<=[.!।\n]))[^.!?।？\n]*[?？][*_]*\s*$", reply)
        if not m or m.start() == 0 and not reply[: m.start()].strip() and m.end() - m.start() == len(reply):
            if m and m.start() == 0:
                return ""
            return reply.strip()
        reply = reply[: m.start()].rstrip()


def short_ack(reply):
    """An acknowledgement is one sentence that reflects back what the user said: the first sentence, unless it gives
    advice or names a dosha (then nothing, and the fixed thanks is used)."""
    first = SENTENCE_END.split(reply.replace("\n", " ").strip())[0].strip(" -*")
    if not first or DOSHA_WORDS.search(first) or ADVICE.search(first):
        return ""
    return first


def drop_dosha_guesses(reply):
    """Remove sentences that name a dosha or a body type (the assessment comes at the end)."""
    parts = SENTENCE_END.split(reply)
    return " ".join(p for p in parts if not DOSHA_WORDS.search(p)).strip()


def say(text):
    return {"kind": "say", "text": text}


def status(text):
    return {"kind": "status", "text": text}


def partial(text):
    return {"kind": "partial", "text": text}
