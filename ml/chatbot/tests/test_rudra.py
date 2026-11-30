"""Merged Rudra app: routing between the Prakriti/lifestyle and skin threads (mock models, no GPU)."""
import os
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [HERE, os.path.join(HERE, "vision"), os.path.join(HERE, "tests")]

import i18n  # noqa: E402
import slots as S  # noqa: E402
from backend import MockBackend  # noqa: E402
from classifier import MockClassifier  # noqa: E402
from rudra_engine import T, RudraSession  # noqa: E402
from test_engine import EN  # noqa: E402


def says(r, text="", image=None):
    return [e["text"] for e in r.respond(text, image=image) if e["kind"] == "say"]


def test_photo_first_then_prakriti_offer():
    r = RudraSession(MockBackend(), MockClassifier())
    out = says(r, "", image="x.jpg")
    assert "Photo analysis" in out[0] and r.last == "skin"
    assert T["offer"]["en"] in out[-1] and i18n.QUESTIONS[0]["en"][0] in out[-1]   # questions offered once
    out = says(r, EN[0])                                    # answer -> Prakriti thread
    assert r.last == "prakriti" and all(f in r.p.slots.filled for f in S.GROUPS[0])
    assert i18n.QUESTIONS[1]["en"][0] in out[-1]


def test_lifestyle_first_photo_midway():
    r = RudraSession(MockBackend(), MockClassifier())
    says(r, "hello")
    says(r, EN[0])
    assert r.p.slots.target[0] == 1                         # topic 2 pending
    out = says(r, "what is this rash?", image="y.jpg")      # photo mid-interview
    assert r.last == "skin" and "Photo analysis" in out[0]
    assert "continue with your Prakriti" in out[-1] and i18n.QUESTIONS[1]["en"][0] in out[-1]
    says(r, "it itches and is red and spreading")           # both threads open: router says skin
    assert r.last == "skin" and r.s.signs.get("itching")
    out = says(r, EN[1])                                    # skin answer to the Prakriti question -> Prakriti
    assert r.last == "prakriti" and r.p.slots.target[0] == 2
    assert sum("continue with your Prakriti" in x for x in out) == 0


def test_resume_reminder_once():
    r = RudraSession(MockBackend(), MockClassifier())
    says(r, "hello")
    says(r, "", image="a.jpg")
    out = says(r, "it itches and is spreading")
    assert r.last == "skin" and not any("continue with your Prakriti" in x for x in out)
    says(r, "khujli hai aur laal hai, 2 mahine se")         # symptoms in Hinglish right after a skin reply
    assert r.last == "skin" and r.p.slots.target[0] == 0


def test_prakriti_result_feeds_skin_advice():
    r = RudraSession(MockBackend(), MockClassifier())
    for m in ["hello"] + EN:
        says(r, m)
    assert r.p.result and r.s.prakriti_line and "KVP" in r.s.prakriti_line
    says(r, "", image="z.jpg")
    sysmsg = [c for c in r.backend.calls if c[0] == "chat"][-1][1][0]["content"]
    assert "Prakriti (from the questionnaire)" in sysmsg


def test_herbs_named_without_refusal():
    r = RudraSession(MockBackend(), MockClassifier())
    says(r, "hello")
    out = says(r, "Can I take ashwagandha for sleep?")
    assert r.last == "prakriti" and i18n.T["out_of_scope"]["en"] not in out[0]
    sysmsg = [c for c in r.backend.calls if c[0] == "chat"][-1][1][0]["content"]
    assert "give no doses" in sysmsg


def test_skin_text_without_photo_and_hindi():
    r = RudraSession(MockBackend(), MockClassifier())
    out = says(r, "मुझे दाद हो गया है, क्या लगाऊँ?")
    assert r.last == "skin" and r.lang == "hi" and r.s.condition.startswith("Tinea")
    assert T["offer"]["hi"] in out[-1]


if __name__ == "__main__":
    for name, f in list(globals().items()):
        if name.startswith("test_"):
            f()
            print("ok", name)
