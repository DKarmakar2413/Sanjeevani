"""
Turn the real Vadu clinical Prakriti records (1100 patients, doctor-assessed) into
10-turn chats in the prakriti_chat_2500 format, as an external test set.

Each patient's questionnaire answers are written as plain patient sentences (fixed
templates, no LLM), grouped into 9 Rudra questions. The held-out final Rudra turn
states the doctor's code (Dr_Prakriti); the score-based Calculated Prakriti is kept
as metadata for comparison.

    python evaluation/data/build_vadu_real_eval.py
    -> data/vadu_real_eval/test.jsonl (+ train.jsonl symlink so eval_qwen3_sft.py --summarize runs)
"""
import json
import os
import re

import pandas as pd

RAW = "/mnt/storage/rudra/ayurtech/part2_slm/data/raw/Prakriti Data_Ayurtech_Vadu.xlsx - Ayurtech_1100 (1).csv"
OUT_DIR = "/mnt/storage/rudra/ayurtech/data/vadu_real_eval"
TRAIN_LINK = "/mnt/storage/rudra/ayurtech/data/prakriti_chat_2500/train.jsonl"

SYSTEM_PROMPT = (
    "You are Rudra, an Ayurvedic physician AI trained on the classical Ayurvedic texts. You assess Prakriti "
    "through a short, simple conversation and explain your reasoning with citations from Charaka Samhita, "
    "Sushruta Samhita and Ashtanga Hridaya."
)
OPENER = "Hi, I'd like to know more about my natural body type."
DOSHA = {"V": "Vata", "P": "Pitta", "K": "Kapha"}

# key -> (column substring, [(regex, phrase)]). Options are tried in order; a matched
# span is blanked so "Irregular" is not also read as "Regular". Several matches = multi-select.
FIELDS = {
    "frame": ("(Body Frame)", [(r"Medium", "medium"), (r"Wide", "broad"), (r"Narrow", "narrow")]),
    "bulk": ("(Body Bulk)", [(r"Well Developed", "well developed"), (r"Moderately", "moderately developed"),
                             (r"Weakly", "weakly developed")]),
    "muscle": ("(Musculature)", [(r"Smooth", "smooth and firm"), (r"Soft", "soft and loose"), (r"Thin", "thin")]),
    "weight": ("(How about changes in your body weight", [
        (r"Stable", "my weight stays stable"),
        (r"Gain weight easily", "I gain weight easily but lose it with difficulty"),
        (r"Difficulty in gaining", "I find it hard to gain weight")]),
    "forehead": ("(Forehead Length)", [(r"Medium", "medium"), (r"Small", "small"), (r"Large", "large")]),
    "skin_look": ("(Skin Appearance)", [
        (r"Moles", "I have some moles, marks, pimples or freckles"),
        (r"Lustrous", "my skin has a natural glow"),
        (r"Crack", "my skin gets cracked, rough or wrinkled")]),
    "skin_colour": ("(Skin Colour", [(r"reddish|yellowish|wheatish", "fair with a reddish, yellowish or wheatish tinge"),
                                     (r"Dark|Dusky", "dark"), (r"Fair", "fair")]),
    "skin_nature": ("(Skin Nature)", [(r"Seasonal", "oily with pimples in some seasons"),
                                      (r"Oily", "oily and clear"), (r"Dry", "dry")]),
    "skin_texture": ("(Skin Texture)", [(r"Thin", "thin"), (r"Thick", "thick"), (r"Delicate", "delicate")]),
    "hair_texture": ("(Hair Texture)", [(r"Thin", "thin, sparse and prone to breaking"),
                                        (r"Moderate", "medium in thickness, with early hair fall or greying"),
                                        (r"Thick", "thick, curly and dense")]),
    "hair_nature": ("बालों की प्रकृति(Hair Nature)?", [(r"Dry", "dry"), (r"Oily", "oily"), (r"Seasonal|Normal", "normal")]),
    "nail_texture": ("(Nails Texture)", [(r"Smooth", "smooth"), (r"Rough", "rough"), (r"Soft", "soft")]),
    "nail_colour": ("(Nails Colour)", [(r"Pinkish white", "pinkish white"), (r"Dusty", "dusty white"),
                                       (r"Reddish", "reddish"), (r"Pink", "pink"), (r"Pale", "pale")]),
    "nail_size": ("(Finger Nail Size)", [(r"Medium", "medium"), (r"Large", "large"), (r"Small", "small")]),
    "brittle": ("(Do you observe you have?)", [
        (r"Non", "my nails are not brittle and my palms, soles and lips do not crack"),
        (r"Brittle|Cracked", "my nails are brittle and my palms, soles and lips crack")]),
    "appetite": ("(How is your appetite", [(r"Irregular", "my appetite is irregular and variable"),
                                          (r"Infrequent|Less", "my appetite is regular but small"),
                                          (r"More|Frequent", "my appetite is regular and strong")]),
    "taste": ("(Taste Preference)", [(r"Sweet", "sweet and bitter"), (r"Sour", "sour and salty"),
                                     (r"Spicy|Pungent", "spicy and astringent")]),
    "digest": ("(Are you able to digest", [
        (r"difficulty", "I always digest my food with difficulty"),
        (r"excess", "I digest normal meals well but get indigestion if I eat too much"),
        (r"Always", "I always digest my food well")]),
    "fats": ("(Do you prefer to take food rich in fats", [(r"Butter|Ghee", "butter and ghee"),
                                                          (r"oily", "oily food"), (r"None", None)]),
    "temp": ("(Does your body temperature", [(r"Lower", "lower than other people's"),
                                            (r"Higher", "higher than other people's"), (r"Variable", "variable")]),
    "sweat": ("(How about your Perspiration", [(r"Profuse", "I sweat a lot"), (r"Moderate", "I sweat moderately"),
                                              (r"Variable", "my sweating varies")]),
    "odour": ("(Do you have body odor", [(r"Very Mild", "very mild"), (r"Mild", "mild"), (r"Strong", "strong")]),
    "weather_like": ("(Which weather do you prefer", [(r"Cold", "cold weather"), (r"Warm", "warm weather"),
                                                      (r"Seasonal", "the time when seasons change")]),
    "weather_ill": ("(In which weather do you have health problems", [
        (r"Respiratory", "I get chest and breathing problems in cold weather"),
        (r"Pain", "I get body pains in cold weather"),
        (r"Warm", "I get health problems in warm weather")]),
    "sleep_amount": ("(How about your sleep", [(r"Moderate", "six to eight hours"), (r"Heavy", "more than eight hours"),
                                              (r"Less", "less than six hours")]),
    "sleep_onset": ("(Do you get sleep immediately", [
        (r"long time", "it takes me a long time to fall asleep"),
        (r"few minutes", "I fall asleep after a few minutes or after reading"),
        (r"Yes", "I fall asleep as soon as I go to bed")]),
    "sleep_quality": ("(Quality of Sleep)", [(r"Deep", "deep"), (r"Shallow", "light"), (r"Moderate|Sound", "sound")]),
    "bowel": ("(How about your bowel habits", [(r"Occasionally", "my bowel habits are occasionally irregular"),
                                              (r"Irregular", "my bowel habits are irregular"),
                                              (r"Regular", "my bowel habits are regular")]),
    "bowel_tend": ("(Do you tend to have", [(r"Constipation", "I tend to get constipated"),
                                           (r"Loose", "I tend to get loose motions"),
                                           (r"None", "I do not get constipation or loose motions")]),
    "stool": ("(Stool Consistency)", [(r"Medium", "normal"), (r"Hard", "hard"), (r"Loose", "loose")]),
    "ill_freq": ("(How frequently do you fall ill", [(r"Rarely", "I rarely fall ill"),
                                                    (r"Moderately", "I sometimes fall ill"),
                                                    (r"Frequently", "I fall ill often")]),
    "ill_cure": ("(If you fall ill do you get cured", [
        (r"Yes", "I usually get better on my own"),
        (r"Moderate", "I need diet, rest and medicine to get better"),
        (r"^No|No,", "it takes me a long time and effort to get better")]),
    "tired": ("(How frequently you feel tired", [(r"Not even", "I do not feel tired even after heavy work"),
                                                (r"routine", "I feel tired even during routine work"),
                                                (r"extra|heavy", "I feel tired only after extra or heavy work")]),
    "movement": ("(Voluntary and Involuntary Movements)", [
        (r"Excessive", "I move my hands, legs and eyebrows a lot"),
        (r"Moderate", "my body movements are moderate"),
        (r"Less", "I make few body movements")]),
    "talk": ("(Amount of speaking)", [(r"Excessive", "I talk a lot"), (r"Moderate", "I talk a moderate amount"),
                                      (r"Less", "I talk little")]),
    "voice": ("(Quality of voice)", [(r"Good Toned", "clear and sharp"), (r"Low", "low and soft"),
                                     (r"Broken", "broken or rough")]),
    "speech_speed": ("(Speed/Style of Speaking)", [(r"Quick", "fast"), (r"Medium", "at a medium pace"),
                                                   (r"Slow", "slowly")]),
    "stress": ("(Mental Strength)", [
        (r"difficulty", "I do not get stressed easily, but once upset I am hard to console"),
        (r"frequently", "I get stressed often, but others can calm me down"),
        (r"easily and cannot", "I get stressed easily and others cannot calm me down easily")]),
    "learn": ("(How quickly you can memorize", [(r"Quickly", "quickly"), (r"Moderately", "at a moderate pace"),
                                               (r"Slowly", "slowly")]),
    "forget": ("(How forget ful you are", [(r"Quickly", "quickly"), (r"Moderately", "moderately fast"),
                                          (r"Slowly", "slowly")]),
    "retain": ("(How is your memory retention", [(r"Good", "good"), (r"Medium", "average"), (r"Poor", "poor")]),
    "routine": ("(Are you a…", [(r"experiment", "I love to change my routines"),
                               (r"Spontaneous", "I am spontaneous but keep a moderate routine"),
                               (r"Regular and routine", "I follow a regular routine"),
                               (r"Moderate", "I keep a moderate routine")]),
    "likes": ("(Do you like to", [(r"interact", "I like to move around, meet people and explore"),
                                  (r"moderately", "I like to move around moderately and not sit for long"),
                                  (r"seated", "I like to sit and focus on my own work")]),
}


MULTI = {"skin_look", "hair_texture", "taste", "fats"}  # multi-select questions; all others keep the first match


def phrases(raw, options, multi):
    s, found = str(raw), []
    for pat, phrase in options:
        m = re.search(pat, s, re.I)
        if m:
            found.append(phrase)
            s = s[: m.start()] + " " * (m.end() - m.start()) + s[m.end() :]
            if not multi:
                break
    if not found:
        raise ValueError(f"unmapped value: {raw!r}")
    return [p for p in found if p is not None]


def join(items):
    return items[0] if len(items) == 1 else ", ".join(items[:-1]) + " and " + items[-1]


def cap(s):
    return s[0].upper() + s[1:]


def patient_turns(f):
    """f: key -> list of phrases. Returns 9 (Rudra question, patient answer) pairs."""
    one = lambda k: join(f[k])
    fats = f"I like {one('fats')}" if f["fats"] else "I do not especially like fatty food"
    return [
        ("How would you describe your body build and weight?",
         f"My body frame is {one('frame')} and my body is {one('bulk')} with {one('muscle')} muscles. "
         f"{cap(one('weight'))}."),
        ("What is your skin like?",
         f"My skin is {one('skin_colour')} and {one('skin_nature')}, and it feels {one('skin_texture')}. "
         f"{cap(join(f['skin_look']))}."),
        ("What are your hair, nails and forehead like?",
         f"My hair is {one('hair_nature')} and {join(f['hair_texture'])}. My nails are {one('nail_size')}, "
         f"{one('nail_texture')} and {one('nail_colour')}, and {one('brittle')}. My forehead is {one('forehead')}."),
        ("How are your appetite and digestion?",
         f"{cap(one('appetite'))}, and {one('digest')}. I prefer {join(f['taste'])} tastes, and {fats}."),
        ("How do you handle heat and cold, and how much do you sweat?",
         f"My body temperature is usually {one('temp')}. {cap(one('sweat'))} and my body odour is {one('odour')}. "
         f"I prefer {one('weather_like')}, and {join(f['weather_ill'])}."),
        ("How do you sleep?",
         f"I sleep {one('sleep_amount')} and my sleep is {one('sleep_quality')}, and {one('sleep_onset')}."),
        ("How are your bowel movements?",
         f"{cap(one('bowel'))}, {one('bowel_tend')}, and my stools are usually {one('stool')}."),
        ("How often do you fall ill, and how is your energy?",
         f"{cap(one('ill_freq'))}, and {one('ill_cure')}. {cap(one('tired'))}, and {one('movement')}."),
        ("How do you speak, handle stress and remember things?",
         f"{cap(one('talk'))}, my voice is {one('voice')}, and I speak {one('speech_speed')}. {cap(one('stress'))}. "
         f"I learn things {one('learn')}, forget them {one('forget')}, and my memory retention is {one('retain')}. "
         f"{cap(one('routine'))}, and {one('likes')}."),
    ]


def main():
    df = pd.read_csv(RAW)
    def column(sub):  # prefer the column that starts with sub (hair texture's name contains hair nature's)
        hits = [c for c in df.columns if sub in c]
        return next((c for c in hits if c.startswith(sub)), hits[0])

    cols = {k: column(sub) for k, (sub, _) in FIELDS.items()}
    assert len(set(cols.values())) == len(cols), "two fields matched the same column"
    os.makedirs(OUT_DIR, exist_ok=True)
    rows = []
    for i, r in df.iterrows():
        feats = {k: phrases(r[cols[k]], FIELDS[k][1], k in MULTI) for k in FIELDS}
        dr = r["Dr_Prakriti"].strip().upper()
        assert re.fullmatch(r"[VPK]{3}", dr) and len(set(dr)) == 3, dr
        msgs = [{"role": "system", "content": SYSTEM_PROMPT}, {"role": "user", "content": OPENER}]
        for q, a in patient_turns(feats):
            msgs += [{"role": "assistant", "content": q}, {"role": "user", "content": a}]
        names = "-".join(DOSHA[c] for c in dr)
        msgs.append({"role": "assistant", "content": f"From what you have told me, your Prakriti is {dr} ({names})."})
        rows.append({
            "id": f"VADU_{i:04d}",
            "source_user_id": r["Custom User ID"],
            "dr_prakriti": dr,
            "calculated_prakriti": r["Calculated Prakriti"].strip(),
            "scores": {"V": int(r["Vata Score"]), "P": int(r["Pitta Score"]), "K": int(r["Kapha Score"])},
            "messages": msgs,
        })
    with open(f"{OUT_DIR}/test.jsonl", "w") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
    for split in ("train", "validation"):
        link = f"{OUT_DIR}/{split}.jsonl"
        if not os.path.exists(link):
            os.symlink(TRAIN_LINK.replace("train", split), link)
    print(f"{len(rows)} chats -> {OUT_DIR}/test.jsonl")


if __name__ == "__main__":
    main()
