"""Skin assistant tests with mock models (no GPU).  python chatbot/tests/test_skin.py"""
import os
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [HERE, os.path.join(HERE, "vision")]

import skin_kb as K  # noqa: E402
from backend import MockBackend  # noqa: E402
from classifier import MockClassifier  # noqa: E402
from skin_engine import SkinSession, T, text_condition  # noqa: E402


def says(s, text="", image=None):
    return [e["text"] for e in s.respond(text, image=image) if e["kind"] == "say"]


def test_photo_any_time():
    b, v = MockBackend(), MockClassifier()
    s = SkinSession(b, v)
    r = says(s, "hello")
    assert len(r) == 1 and not v.calls
    r = says(s, "", image="x.jpg")                      # photo without text
    assert v.calls == ["x.jpg"] and s.condition == "Eczema Photos" and s.source == "photo"
    assert T["photo_head"]["en"] in r[0] and "Eczema" in r[0] and "72%" in r[0]
    assert T["ask_symptoms"]["en"] in r[1]              # asks for the signs once
    sysmsg = [c for c in b.calls if c[0] == "chat"][-1][1][0]["content"]
    assert "Panchatikta ghrita guggulu" in sysmsg and "Vicharchika" in sysmsg
    r = says(s, "It itches a lot and is dry and scaly")
    assert s.signs == {"itching": True, "dry_scaly": True} and s.dosha_profile() == {"V": 1, "P": 0, "K": 1}
    assert T["ask_symptoms"]["en"] not in r[0]
    sysmsg = [c for c in b.calls if c[0] == "chat"][-1][1][0]["content"]
    assert "Dosha involvement" in sysmsg
    r = says(s, "here is another one", image="y.jpg")  # a second photo later
    assert v.calls == ["x.jpg", "y.jpg"]


def test_text_only_and_languages():
    s = SkinSession(MockBackend(), MockClassifier())
    r = says(s, "Mujhe daad ho gaya hai, kya lagaun?")
    assert s.lang == "hl" and s.condition.startswith("Tinea") and T["invite_photo"]["hl"] in r[0]
    s = SkinSession(MockBackend(), MockClassifier())
    says(s, "मेरे हाथ पर सफ़ेद दाग हैं")
    assert s.lang == "hi" and s.condition.startswith("Light Diseases")
    assert text_condition("my dad has a skill") is None


def test_urgent_class_shows_referral():
    s = SkinSession(MockBackend(), MockClassifier(label="Melanoma Skin Cancer Nevi and Moles"))
    r = says(s, "", image="m.jpg")
    assert "dermatologist" in r[0]


def test_herbs_not_blocked():
    b = MockBackend()
    s = SkinSession(b, MockClassifier())
    r = says(s, "Can I take ashwagandha and neem for eczema?")
    assert "(mock reply)" in r[0]                        # no refusal any more
    assert s.condition == "Eczema Photos"


def test_emergency_kept():
    s = SkinSession(MockBackend(), MockClassifier())
    r = says(s, "my lips are swelling and I have chest pain")
    assert "112" in r[0]


if __name__ == "__main__":
    for name, f in list(globals().items()):
        if name.startswith("test_"):
            f()
            print("ok", name)
