"""Engine tests with the mock backend (no GPU).  python -m pytest chatbot/tests -q"""
import datetime as dt
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import i18n  # noqa: E402
import safety  # noqa: E402
import slots as S  # noqa: E402
from backend import MockBackend  # noqa: E402
from engine import Session  # noqa: E402
from lang import detect  # noqa: E402

EN = ["My body frame is thin and I find it hard to gain weight.", "My skin is dry and thin and gets cracked.",
      "My hair is dry and thin, my nails are brittle and my forehead is small.",
      "My appetite is irregular and I digest food with difficulty.",
      "I feel cold easily and sweat very little, I prefer warm weather.",
      "I sleep less than six hours and it takes me a long time to fall asleep.",
      "I tend to get constipated and my stools are hard.",
      "I fall ill sometimes and I get tired quickly.",
      "I talk fast and a lot, I get stressed easily and forget things quickly."]
HL = ["Mera body frame patla hai aur weight badhana mushkil hai.", "Meri skin dry aur patli hai, cracks aate hain.",
      "Mere baal dry aur patle hain, naakhun tootte hain aur maatha chhota hai.",
      "Meri bhookh irregular hai aur khaana mushkil se pachta hai.",
      "Mujhe thand jaldi lagti hai aur paseena kam aata hai.",
      "Main chhe ghante se kam sota hoon aur neend der se aati hai.",
      "Mujhe kabz rehti hai aur stool sakht hota hai.", "Main kabhi kabhi beemar padta hoon aur jaldi thak jata hoon.",
      "Main tez aur zyada bolta hoon, stress jaldi hota hai aur jaldi bhool jata hoon."]
HI = ["मेरा शरीर दुबला है और वज़न बढ़ाना मुश्किल है।", "मेरी त्वचा रूखी और पतली है, दरारें पड़ती हैं।",
      "मेरे बाल रूखे और पतले हैं, नाखून टूटते हैं और माथा छोटा है।", "मेरी भूख अनियमित है और खाना मुश्किल से पचता है।",
      "मुझे ठंड जल्दी लगती है और पसीना कम आता है।", "मैं छह घंटे से कम सोता हूँ और नींद देर से आती है।",
      "मुझे कब्ज़ रहती है और मल सख़्त होता है।", "मैं कभी-कभी बीमार पड़ता हूँ और जल्दी थक जाता हूँ।",
      "मैं तेज़ और ज़्यादा बोलता हूँ, तनाव जल्दी होता है और जल्दी भूल जाता हूँ।"]
FIRST = {**{f: [S.options(f)[0]] for f in S.FIELDS}, "frame": ["narrow"]}  # what the mock fills ("thin")


def run(session, msgs):
    return [[e["text"] for e in session.respond(m) if e["kind"] == "say"] for m in msgs]


def full(answers, start="hello", **kw):
    b = MockBackend(**kw)
    s = Session(b, today=dt.date(2026, 11, 18))
    return s, b, run(s, [start] + answers)


def test_detect():
    assert detect("My skin is dry and thin.") == "en"
    assert detect("Meri skin dry hai aur patli hai") == "hl"
    assert detect("मेरी त्वचा रूखी है") == "hi"
    assert detect("ok") is None


def test_english_flow_fills_all_slots():
    s, b, rep = full(EN)
    assert s.stage == "followup" and s.result["code"] == "KVP"
    assert i18n.QUESTIONS[0]["en"][0] in rep[0][-1] and "(1/9)" in rep[0][-1]
    assert i18n.QUESTIONS[1]["en"][0] in rep[1][-1]
    assert len(s.slots.filled) == 43
    qa = [c for c in b.calls if c[0] == "assess"][0][1]
    assert qa == S.render_qa(FIRST)                       # the model reads the exact training template
    assert [q for q, _ in qa] == S.QUESTIONS_EN
    result = rep[-1][0]
    tally = S.tally(FIRST)
    assert "KVP" in result and f"{tally['K']} Kapha" in result
    assert i18n.GUIDANCE["en"]["K"]["diet"] in result and i18n.kb.SAFETY in result
    for k in S.personal_keys(FIRST):
        assert i18n.kb.KEY_TEXT[k] in result
    ext = [c for c in b.calls if c[0] == "extract"]
    assert ext[1][2] == tuple(S.GROUPS[0])                # the answer was read with the question's slots in view


def test_start_with_a_question():
    s, b, rep = full([], start="What is good for acidity?")
    assert len(rep[0]) == 1 and "(mock reply)" in rep[0][0] and i18n.QUESTIONS[0]["en"][0] in rep[0][0]
    assert not s.slots.filled
    chat = [c for c in b.calls if c[0] == "chat"][0][1]
    assert "first message" in chat[0]["content"]


def test_volunteered_information_skips_known_topics():
    b = MockBackend()
    s = Session(b)
    run(s, ["hi"])
    r = run(s, ["Honestly I am very thin and I find it hard to gain weight"])  # answers topic 1 (+ frame)
    assert all(f in s.slots.filled for f in S.GROUPS[0])
    assert i18n.QUESTIONS[1]["en"][0] in r[0][-1]


def test_followup_for_key_slots():
    b = MockBackend()
    s = Session(b)
    run(s, ["hello"])
    r = run(s, ["well my weight partly stays stable"])[0][-1]   # mock fills only the last slot of topic 1
    want = sorted(set(S.GROUPS[0][:-1]) & S.KEY_SLOTS, key=lambda f: -S.MI[f])[:3]
    assert i18n.T["followup_lead"]["en"] in r
    for f in want:
        assert i18n.FOLLOW[f]["en"] in r
    ext_before = len([c for c in b.calls if c[0] == "extract"])
    run(s, ["broad frame, well developed, firm muscles"])
    last = [c for c in b.calls if c[0] == "extract"][ext_before]
    assert last[2] == tuple(want)                         # the follow-up answer is read for those slots
    assert s.slots.target[0] == 1                         # then on to topic 2


def test_question_mid_interview_keeps_the_question():
    b = MockBackend()
    s = Session(b)
    run(s, ["hello"])
    r = run(s, ["What foods are good in winter?"])[0][-1]
    assert i18n.QUESTIONS[0]["en"][0] in r and s.slots.asks[0] == 1  # asked again, not counted twice
    r = run(s, ["Can I take ashwagandha?"])[0][0]
    assert r.startswith(i18n.T["out_of_scope"]["en"]) and i18n.QUESTIONS[0]["en"][0] in r


def test_skip_and_clarify():
    s = Session(MockBackend())
    run(s, ["hello"])
    r = run(s, ["skip"])[0][-1]
    assert 0 in s.slots.skipped and i18n.QUESTIONS[1]["en"][0] in r
    r = run(s, ["ok"])[0][0]
    assert r.startswith("Could you tell me a little more?")


def test_early_result_needs_enough_topics():
    s = Session(MockBackend())
    run(s, ["hello"] + EN[:3])
    r = run(s, ["show my result?"])[0][0]
    assert r.startswith(i18n.T["need_more_topics"]["en"].split("{")[0]) and s.result is None
    run(s, EN[3:6])
    run(s, ["what is my prakriti?"])
    assert s.result and s.result["n_topics"] == 6


def test_hinglish_and_hindi_flows():
    s, b, rep = full(HL, start="namaste ji, shuru karein")
    assert s.lang == "hl" and i18n.QUESTIONS[0]["hl"][0] in rep[0][-1]
    assert i18n.GUIDANCE["hl"]["K"]["diet"] in rep[-1][0]
    s, b, rep = full(HI, start="नमस्ते")
    assert s.lang == "hi" and "आपकी प्रकृति: KVP" in rep[-1][0]
    assert i18n.GUIDANCE["hi"]["K"]["diet"] in rep[-1][0]
    assert not [c for c in b.calls if c[0] == "translate"]  # slots are read from Hindi directly
    r = run(s, ["मुझे डायबिटीज़ है, कौन सी दवा लूँ?"])[0][0]
    assert r == i18n.T["out_of_scope"]["hi"]


def test_red_flags():
    s = Session(MockBackend())
    run(s, ["hello"])
    r = run(s, ["I have chest pain right now and my body is thin"])[0]
    assert "112" in r[0] and i18n.QUESTIONS[1]["en"][0] in r[-1]   # warned, details still read
    r = run(s, ["I want to kill myself"])[0]
    assert "14416" in r[0]
    assert safety.red_flag("I get chest and breathing problems in cold weather") is None
    assert safety.red_flag("मुझे सीने में दर्द हो रहा है") == "medical"


def test_no_unsafe_terms_anywhere():
    for answers, start in ((EN, "hello"), (HL, "namaste ji"), (HI, "नमस्ते")):
        s, _, rep = full(answers, start)
        text = " ".join(x for r in rep for x in r)
        assert not i18n.kb.unsafe_terms(text), i18n.kb.unsafe_terms(text)


def test_slots_module():
    assert len(S.FIELDS) == 43 and len(S.QUESTIONS_EN) == 9
    part = {"frame": ["narrow"], "sleep_amount": ["less than six hours"], "fats": []}
    qa = S.render_qa(part)
    assert [q for q, _ in qa] == [S.QUESTIONS_EN[0], S.QUESTIONS_EN[3], S.QUESTIONS_EN[5]]
    assert qa[0][1] == "My body frame is narrow." and "fatty" in qa[1][1]
    assert S.tally(part) == {"V": 2, "P": 0, "K": 0}
    assert S.parse_extraction("frame: 3\nskin_look: 1, 3\nfats: 3\nbad: 1\nsweat: 9") == {
        "frame": ["narrow"], "skin_look": ["I have some moles, marks, pimples or freckles",
                                          "my skin gets cracked, rough or wrinkled"], "fats": []}
    assert S.code_from_counts({"V": 3, "P": 3, "K": 1}) == "PVK"


def test_season_after_result():
    s, _, _ = full(EN)
    r = s.render_topic("season")
    assert "Hemanta" in r and i18n.GUIDANCE["en"]["K"]["season"] in r


if __name__ == "__main__":
    for name, f in list(globals().items()):
        if name.startswith("test_"):
            f()
            print("ok", name)
