"""Model backends.

QwenBackend: one Qwen3-8B in 4-bit with two LoRA adapters (the evaluated hybrid, seed 42):
  * "aug": robustness-augmented fine-tune (evaluation/robustness_task/step3) -> the Prakriti code;
  * "cot": reasoning fine-tune (step4) -> Steps 1-3, then (after the aug code is inserted at Step 4) the rest of
    the reasoning, the visible answer and the [Guidance: ...] marker;
  * adapters disabled (plain Qwen3-8B): Hindi -> English translation of answers, labelling each interview message
    (answer / question / both), and the conversational replies (chat_stream: sampled, streamed, prompted with
    knowledge-base notes; the engine checks every reply against the blocklist).
Assessment prompts and decoding match the evaluation (run_eval.py / build_hybrid.py): greedy, same system prompt
and opener.

MockBackend: no GPU; for tests and UI work. Its "assessment" is a fixed, clearly fake output.
"""
import os
os.environ.setdefault("HF_HUB_OFFLINE", "1")  # model is cached; avoid network retries
import re
import sys
import threading

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TASK = os.path.join(ROOT, "evaluation", "robustness_task")
sys.path.insert(0, TASK)
from run_eval import prakriti_code  # noqa: E402
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import slots  # noqa: E402

SYSTEM = ("You are Rudra, an Ayurvedic physician AI trained on the classical Ayurvedic texts. You assess Prakriti "
          "through a short, simple conversation and explain your reasoning with citations from Charaka Samhita, "
          "Sushruta Samhita and Ashtanga Hridaya.")
OPENER = "Hi, I'd like to know more about my natural body type."
COT_PREFILL = "<think>\nStep 1. Signs in each answer:\n"
CUT = "Step 4. Clinical assessment: "
AUG_CODE_RE = re.compile(r"Prakriti is ([VPK]{3})\b")

DEFAULT_AUG = os.path.join(TASK, "step3", "models", "aug_seed42", "lora_adapters")
DEFAULT_COT = os.path.join(TASK, "step4", "models", "cot_seed42", "lora_adapters")


TRANSLATE = ("You are a careful medical interpreter. Translate the user's Hindi text into plain, natural English. "
             "Translate exactly: keep every detail, do not add, drop, explain or interpret anything. Reply with the "
             "English translation only.")


def chat_messages(qa):
    """qa: [(english_question, answer_text)] for the questions answered, in the order asked."""
    msgs = [{"role": "system", "content": SYSTEM}, {"role": "user", "content": OPENER}]
    for q, a in qa:
        msgs += [{"role": "assistant", "content": q}, {"role": "user", "content": a}]
    return msgs


class QwenBackend:
    def __init__(self, base="Qwen/Qwen3-8B", aug=DEFAULT_AUG, cot=None, device=0):
        import torch
        from peft import PeftModel
        from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig

        self.torch = torch
        self.tok = AutoTokenizer.from_pretrained(base)
        self.tok.padding_side = "left"
        if self.tok.pad_token is None:
            self.tok.pad_token = self.tok.eos_token
        model = AutoModelForCausalLM.from_pretrained(
            base,
            quantization_config=BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type="nf4",
                                                   bnb_4bit_compute_dtype=torch.float16,
                                                   bnb_4bit_use_double_quant=True),
            torch_dtype=torch.float16, device_map={"": device}, attn_implementation="sdpa")
        self.model = PeftModel.from_pretrained(model, aug, adapter_name="aug")
        if cot:  # the reasoning adapter is optional: slot filling gives the tally and personal items directly
            self.model.load_adapter(cot, adapter_name="cot")
        self.model.eval()
        self.lock = threading.Lock()  # one generation at a time on the GPU
        self.hindi_mode = os.environ.get("RUDRA_HINDI_SLOTS", "direct")  # "direct" or "translate"

    # -------------------------------------------------------------- low level
    def _prompt(self, msgs, thinking, prefill=""):
        return self.tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True,
                                            enable_thinking=thinking) + prefill

    def _generate(self, prompts, adapters, max_new_tokens, stop=None):
        """Greedy generation for a batch; adapters: list of adapter names or None (base model) per prompt.
        stop: per prompt, a function(text) -> bool that ends that sequence early."""
        torch = self.torch
        from transformers import StoppingCriteria, StoppingCriteriaList

        enc = self.tok(prompts, return_tensors="pt", padding=True, add_special_tokens=False).to(self.model.device)
        n_in = enc["input_ids"].shape[1]
        kw = dict(max_new_tokens=max_new_tokens, do_sample=False, temperature=None, top_p=None, top_k=None,
                  eos_token_id=[self.tok.eos_token_id], pad_token_id=self.tok.pad_token_id)
        if stop:
            tok = self.tok

            class Stop(StoppingCriteria):
                def __call__(self, ids, scores, **_):
                    done = []
                    for i, row in enumerate(ids):
                        f = stop[i]
                        done.append(bool(f) and f(tok.decode(row[n_in:][-60:], skip_special_tokens=True)))
                    return torch.tensor(done, device=ids.device)

            kw["stopping_criteria"] = StoppingCriteriaList([Stop()])
        with self.lock, torch.no_grad():
            if all(a is None for a in adapters):
                with self.model.disable_adapter():
                    out = self.model.generate(**enc, **kw)
            elif len(set(adapters)) == 1:
                self.model.set_adapter(adapters[0])
                out = self.model.generate(**enc, **kw)
            else:  # mixed-adapter batch (PEFT LoRA); "__base__" = adapters off for that row
                out = self.model.generate(**enc, **kw, adapter_names=[a or "__base__" for a in adapters])
        return self.tok.batch_decode(out[:, n_in:], skip_special_tokens=True)

    def _base_chat(self, system, user, max_new_tokens):
        msgs = [{"role": "system", "content": system}, {"role": "user", "content": user}]
        return self._generate([self._prompt(msgs, thinking=False)], [None], max_new_tokens)[0].strip()

    # -------------------------------------------------------------- tasks
    def complete(self, system, user, max_new_tokens=100):
        """One greedy completion from the plain model (no thinking)."""
        return self._base_chat(system, user, max_new_tokens)

    def translate_to_english(self, text):
        return self._base_chat(
            "You are a careful medical interpreter. Translate the patient's Hindi text into plain, natural English. "
            "Translate exactly: keep every detail, do not add, drop, explain or interpret anything. Reply with the "
            "English translation only.", text, max_new_tokens=200)

    def classify(self, text, labels):
        """labels: {label: description}; returns one label (or 'other')."""
        menu = "\n".join(f"- {k}: {v}" for k, v in labels.items())
        out = self._base_chat(
            "You route messages for an Ayurvedic lifestyle chatbot. The message may be in English, Hindi or "
            "Hinglish. Reply with exactly one label from the list and nothing else.",
            f"Labels:\n{menu}\n\nMessage: {text}\n\nLabel:", max_new_tokens=8).lower()
        for k in labels:
            if re.search(rf"\b{re.escape(k)}\b", out):
                return k
        return "other"

    def intent(self, question, text):
        """Is the user's message an answer to the interview question, a question/chat of their own, or both?"""
        out = self._base_chat(
            "You label one chat message. The assistant had asked the user a question about their body or habits. "
            "Labels: ANSWER = the message gives information about the user that answers the question, even partly "
            "or briefly; QUESTION = the user asks something, greets, or chats without answering; BOTH = it "
            "answers and also asks something. The message may be in English, Hindi or Hinglish. Reply with one "
            "label only.",
            f"Assistant's question: {question}\nUser's message: {text}\n\nLabel:", max_new_tokens=4).lower()
        for k in ("both", "answer", "question"):
            if k in out:
                return k
        return "question"

    def extract_slots(self, items, max_new_tokens=160, batch=4):
        """Slot filling. items: [(message, last question asked or "", [fields asked about])] -> [{field: [phrases]}].
        Plain Qwen3-8B, greedy, one batch."""
        items = list(items)
        if self.hindi_mode == "translate":  # Devanagari -> English first (base model), then read the slots
            idx = [i for i, it in enumerate(items) if slots.has_devanagari(it[0])]
            if idx:
                ps = [self._prompt([{"role": "system", "content": TRANSLATE}, {"role": "user", "content": items[i][0]}],
                                   thinking=False) for i in idx]
                en = []
                for j in range(0, len(ps), batch):
                    en += self._generate(ps[j:j + batch], [None] * len(ps[j:j + batch]), 250)
                for i, e in zip(idx, en):
                    items[i] = (e.strip(),) + tuple(items[i][1:])
        prompts = [self._prompt(slots.extraction_messages(*it), thinking=False) for it in items]
        outs = []
        for i in range(0, len(prompts), batch):
            outs += self._generate(prompts[i:i + batch], [None] * len(prompts[i:i + batch]), max_new_tokens)
        return [slots.parse_extraction(o) for o in outs]

    def assess_codes(self, qas, batch=4):
        """assess_code for several conversations (batched; evaluation)."""
        out = []
        for i in range(0, len(qas), batch):
            chunk = qas[i:i + batch]
            texts = self._generate([self._prompt(chat_messages(qa), thinking=False) for qa in chunk],
                                   ["aug"] * len(chunk), 700, stop=[lambda s: bool(AUG_CODE_RE.search(s))] * len(chunk))
            out += [{"code": prakriti_code(t), "counts": aug_counts(t), "text": t.strip()} for t in texts]
        return out

    def chat_stream(self, messages, max_new_tokens=350, max_prompt=2600):
        """Plain Qwen3-8B (adapters off), no thinking, sampled; yields the reply so far after each new token."""
        from transformers import TextIteratorStreamer

        torch = self.torch
        messages = list(messages)
        prompt = self._prompt(messages, thinking=False)
        while len(self.tok(prompt, add_special_tokens=False)["input_ids"]) > max_prompt and len(messages) > 2:
            del messages[1]  # drop the oldest history message (attention memory grows with the square of length)
            prompt = self._prompt(messages, thinking=False)
        enc = self.tok([prompt], return_tensors="pt", add_special_tokens=False).to(self.model.device)
        streamer = TextIteratorStreamer(self.tok, skip_prompt=True, skip_special_tokens=True, timeout=300)
        kw = dict(**enc, max_new_tokens=max_new_tokens, do_sample=True, temperature=0.2, top_p=0.8, top_k=20,
                  repetition_penalty=1.1, eos_token_id=[self.tok.eos_token_id], pad_token_id=self.tok.pad_token_id,
                  streamer=streamer)
        err = []

        def run():
            try:
                torch.cuda.empty_cache()
                with self.lock, torch.no_grad(), self.model.disable_adapter():
                    self.model.generate(**kw)
            except Exception as e:  # surfaced after the stream ends
                err.append(e)
                torch.cuda.empty_cache()
                streamer.end()

        threading.Thread(target=run, daemon=True).start()
        text = ""
        for piece in streamer:
            text += piece
            yield text
        if err:
            raise err[0]

    def assess_code(self, qa):
        """Augmented adapter, stopped as soon as it states the code (~330 tokens). Its explanation lists the signs
        per dosha with counts, which we keep. Returns {code, counts: {V,P,K} or None, text}."""
        out = self._generate([self._prompt(chat_messages(qa), thinking=False)], ["aug"], 700,
                             stop=[lambda s: bool(AUG_CODE_RE.search(s))])[0]
        return {"code": prakriti_code(out), "counts": aug_counts(out), "text": out.strip()}

    def reason(self, qa, code):
        """Reasoning adapter: Steps 1-3, the given code inserted at Step 4 (the evaluated hybrid), then Step 4's
        match / differs statement and Step 5, stopping at </think>. The visible answer and guidance marker are not
        generated: Step 5 names the same personal items as the marker (220/220 test chats). Returns the reasoning
        text (without <think>)."""
        prompt = self._prompt(chat_messages(qa), thinking=True, prefill=COT_PREFILL)
        head = COT_PREFILL + self._generate([prompt], ["cot"], 1000, stop=[lambda s: CUT in s])[0]
        if CUT not in head:
            return head
        prefill = head.split(CUT, 1)[0] + CUT + (code or "")
        tail = self._generate([prompt[: -len(COT_PREFILL)] + prefill], ["cot"], 250,
                              stop=[lambda s: "</think>" in s])[0]
        return (prefill + tail).split("</think>")[0].replace("<think>", "").strip()

    def assess(self, qa):
        a = self.assess_code(qa)
        return {**a, "reasoning": self.reason(qa, a["code"])}


def aug_counts(text):
    m = {d[0]: re.search(rf"{d} signs: .*?\((\d+) in total\)", text) for d in ("Vata", "Pitta", "Kapha")}
    if not any(m.values()):
        return None
    return {k: int(v.group(1)) if v else 0 for k, v in m.items()}


def step5_keys(reasoning, known):
    """Personal-advice keys named in Step 5 (only known knowledge-base keys)."""
    m = re.search(r"Step 5\.(.*)", reasoning)
    if not m or "personal advice on" not in m.group(1):
        return []
    line = m.group(1).split("personal advice on", 1)[1]
    found = [(line.find(k), k) for k in known if re.search(rf"(?<![a-z]){re.escape(k)}(?![a-z])", line)]
    # drop keys contained in a longer matched key (e.g. "stress" inside "frequent stress")
    keys = [k for _, k in sorted(found) if not any(k != o and k in o for _, o in found)]
    return keys[:3]


def departs(code, counts):
    """True if the code puts a dosha above one with more signs (ties are not a departure)."""
    if not code or not counts:
        return False
    return any(counts[code[i]] < counts[code[j]] for i in range(3) for j in range(i + 1, 3))


class MockBackend:
    """Deterministic stand-in for tests: echoes translations, labels nothing, returns a fixed fake assessment."""

    def __init__(self, code="KVP", departs=False, keys=("constipation", "slow to fall asleep")):
        self.code, self.departs, self.keys = code, departs, list(keys)
        self.calls = []

    def complete(self, system, user, max_new_tokens=100):
        self.calls.append(("complete", user))
        low = user.lower()
        if user.endswith("Thread:"):  # merged-app router: skin words -> A
            return "A" if re.search(r"itch|burn|red|scal|spread|week|khujli|jalan|cream|apply", low) else "B"
        out = []
        for word, key in (("itch", "itching"), ("khujli", "itching"), ("खुजली", "itching"), ("burn", "burning"),
                          ("jalan", "burning"), ("dry", "dry_scaly"), ("scal", "dry_scaly"), ("red", "red")):
            if word in low:
                out.append(f"{key}: yes")
        return "\n".join(out) or "none"

    def translate_to_english(self, text):
        self.calls.append(("translate", text))
        return f"[EN] {text}"

    def classify(self, text, labels):
        self.calls.append(("classify", text))
        return "other"

    def extract_slots(self, items):
        """Fake slot filler: a self-description in reply to a question fills that question's slots with the first
        option; 'thin' fills the body frame; questions and greetings fill nothing."""
        out = []
        for text, _, fields in items:
            self.calls.append(("extract", text, tuple(fields)))
            low = text.lower().strip()
            if low.endswith("?") and len(low.split()) <= 8 or re.fullmatch(r"(hi|hello|hey|namaste|नमस्ते)\W*", low) \
                    or re.search(r"\bitch|spreading|khujli", low):  # skin-problem symptoms fill no Prakriti slot
                out.append({})
                continue
            found = {f: [slots.options(f)[0]] for f in fields} if fields and len(low.split()) >= 3 else {}
            if "partly" in low and fields:
                found = {fields[-1]: [slots.options(fields[-1])[0]]}
            if "thin" in low or "patla" in low or "दुबला" in low:
                found["frame"] = ["narrow"]
            out.append(found)
        return out

    def chat_stream(self, messages, max_new_tokens=350, max_prompt=3500):
        self.calls.append(("chat", messages))
        yield "(mock"
        yield "(mock reply)"

    def assess_code(self, qa):
        self.calls.append(("assess", qa))
        c = self.code
        counts = {"V": 12, "P": 9, "K": 18} if not self.departs else {"V": 12, "P": 9, "K": 11}
        return {"code": c, "counts": counts, "text": f"(mock) ... your Prakriti is {c}"}

    def reason(self, qa, code):
        self.calls.append(("reason", code))
        names = {"V": "Vata", "P": "Pitta", "K": "Kapha"}
        claim = ("It differs from the tally: placed above although it has fewer signs. The answers alone do not "
                 "settle this, so a practitioner should confirm it." if self.departs else "It matches the tally.")
        return (f"Step 1. Signs in each answer:\n- (mock)\nStep 2. Tally: Vata 12, Pitta 9, Kapha 18.\n"
                f"Step 3. Order by the tally: Kapha 18 > Vata 12 > Pitta 9 (gaps 6 and 3).\n"
                f"{CUT}{code} ({'-'.join(names[x] for x in code)}). {claim}\n"
                f"Step 5. Guidance follows the main dosha, {names[code[0]]}, plus personal advice on "
                f"{' and '.join(self.keys)}.")
