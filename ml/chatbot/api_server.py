"""Sanjeevani REST API: the fine-tuned models behind HTTP endpoints.

    # real models on one free GPU among 1-6 (needs ~8 GB), API key from $SANJEEVANI_API_KEY or chatbot/.api_key
    CUDA_VISIBLE_DEVICES=4 python chatbot/api_server.py --port 8000
    python chatbot/api_server.py --mock --no-auth          # no GPU, fake models (for trying the API)

Endpoints (JSON unless noted; send the key as header  X-API-Key: <key>):
  GET  /health                      models loaded, device
  GET  /v1/prakriti/questions       the 9 interview topics the Prakriti model was trained on
  POST /v1/prakriti                 {"answers": [{"question": str, "answer": str}, ...]}
                                    -> Prakriti code from the fine-tuned Qwen3-8B LoRA, per-dosha sign counts, explanation
  POST /v1/skin   (multipart)       image=<file>, k=3, language=en|hi|hl
                                    -> top-k conditions from the fine-tuned DINOv2 with Ayurvedic notes and referral flags
  POST /v1/chat                     {"message": str, "session_id": str|null, "language": "auto"|"en"|"hi"|"hl"}
                                    -> the full Sanjeevani assistant (lifestyle chat, Prakriti interview, skin advice);
                                       pass the returned session_id back to continue the conversation
  POST /v1/chat/image (multipart)   image=<file>, message, session_id, language: same, with a skin photo
  DELETE /v1/chat/{session_id}      forget a conversation
Interactive docs: http://<host>:<port>/docs

The GPU runs one request at a time (requests queue). Conversations live in memory for 2 hours of inactivity and are
lost on restart. Nothing is written to disk except uploaded photos, held in a temp file only while being classified.
Research prototype: not a medical device; every response carries a disclaimer.
"""
import argparse
import os
import secrets
import sys
import tempfile
import threading
import time
import uuid

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "vision"))

import uvicorn  # noqa: E402
from fastapi import Depends, FastAPI, File, Form, Header, HTTPException, UploadFile  # noqa: E402
from pydantic import BaseModel, Field  # noqa: E402

import slots as S  # noqa: E402
from backend import departs  # noqa: E402
from rudra_engine import RudraSession  # noqa: E402
from skin_kb import SKIN  # noqa: E402

DISCLAIMER = ("Research prototype, not a medical device. AI estimates are not a diagnosis; herbal treatment should be "
              "taken under a qualified Vaidya, and anything severe, spreading or changing needs a doctor. "
              "Emergency (India): 112.")
DOSHA = {"V": "Vata", "P": "Pitta", "K": "Kapha"}
SESSION_TTL, MAX_SESSIONS, MAX_IMAGE = 2 * 3600, 500, 10 * 1024 * 1024

BACKEND = VISION = None
API_KEY = None
GPU = threading.Lock()  # one model call at a time on the GPU
SESSIONS = {}  # id -> [RudraSession, last_used]
SESS_LOCK = threading.Lock()

app = FastAPI(title="Sanjeevani API", version="1.0",
              description="Ayurvedic assistant: fine-tuned Qwen3-8B (Prakriti) and DINOv2 (skin). " + DISCLAIMER)


def check_key(x_api_key: str | None = Header(default=None)):
    if API_KEY and not (x_api_key and secrets.compare_digest(x_api_key, API_KEY)):
        raise HTTPException(401, "missing or wrong X-API-Key")


# ----------------------------------------------------------------------------------------------- health / questions
@app.get("/health")
def health():
    import torch
    return {"status": "ok", "mock": type(BACKEND).__name__.startswith("Mock"),
            "device": torch.cuda.get_device_name(0) if torch.cuda.is_available() else "cpu",
            "open_sessions": len(SESSIONS)}


@app.get("/v1/prakriti/questions", dependencies=[Depends(check_key)])
def prakriti_questions():
    return {"questions": S.QUESTIONS_EN,
            "note": "Answer in English, in your own words; any subset works, but 6 or more topics give a more "
                    "reliable result. The model was evaluated with these exact questions."}


# ----------------------------------------------------------------------------------------------- Prakriti
class QA(BaseModel):
    question: str = Field(..., max_length=600)
    answer: str = Field(..., max_length=2000)


class PrakritiIn(BaseModel):
    answers: list[QA] = Field(..., min_length=1, max_length=20)


@app.post("/v1/prakriti", dependencies=[Depends(check_key)])
def prakriti(req: PrakritiIn):
    qa = [(a.question.strip(), a.answer.strip()) for a in req.answers if a.answer.strip()]
    if not qa:
        raise HTTPException(422, "all answers are empty")
    t0 = time.time()
    with GPU:
        out = BACKEND.assess_code(qa)
    code = out.get("code")
    if not code:
        raise HTTPException(502, "the model did not return a Prakriti code; try fuller answers")
    counts = out.get("counts")
    return {"prakriti_code": code, "doshas_in_order": [DOSHA[c] for c in code], "dominant": DOSHA[code[0]],
            "sign_counts": {DOSHA[k]: v for k, v in counts.items()} if counts else None,
            "differs_from_sign_count": departs(code, counts) if counts else None,
            "explanation": out.get("text", ""), "seconds": round(time.time() - t0, 1), "disclaimer": DISCLAIMER}


# ----------------------------------------------------------------------------------------------- skin photo
def read_image(image: UploadFile):
    data = image.file.read(MAX_IMAGE + 1)
    if len(data) > MAX_IMAGE:
        raise HTTPException(413, "image larger than 10 MB")
    if not data:
        raise HTTPException(422, "empty image")
    suffix = os.path.splitext(image.filename or "")[1].lower() or ".jpg"
    if suffix not in (".jpg", ".jpeg", ".png", ".webp", ".bmp", ".gif"):
        raise HTTPException(415, "send a JPEG, PNG or WebP image")
    f = tempfile.NamedTemporaryFile(suffix=suffix, delete=False)
    f.write(data)
    f.close()
    return f.name


@app.post("/v1/skin", dependencies=[Depends(check_key)])
def skin(image: UploadFile = File(...), k: int = Form(3), language: str = Form("en")):
    lang = language if language in ("en", "hi", "hl") else "en"
    path = read_image(image)
    try:
        with GPU:
            top = VISION.predict(path, k=max(1, min(k, 23)))
            allp = dict(VISION.predict(path, k=23)) if len(top) < 23 else dict(top)
    except Exception as e:
        raise HTTPException(422, f"could not read the image ({type(e).__name__})")
    finally:
        os.unlink(path)
    preds = []
    for label, p in top:
        kb = SKIN.get(label, {})
        preds.append({"label": label, "name": kb.get("name", {}).get(lang, label), "probability": round(p, 4),
                      "urgency": kb.get("urgency"), "ayurveda": kb.get("ayurveda"), "doshas": kb.get("doshas"),
                      "internal": kb.get("internal"), "external": kb.get("external"), "diet": kb.get("diet"),
                      "lifestyle": kb.get("lifestyle"), "see_a_doctor_if": kb.get("doctor"),
                      "references": kb.get("refs")})
    urgent = any(SKIN.get(l, {}).get("urgency") == "urgent" and p >= 0.15 for l, p in allp.items())
    return {"predictions": preds, "confident": top[0][1] >= 0.45, "refer_to_dermatologist": urgent,
            "note": "Top-1 accuracy on the DermNet test set is 72% (88% top-3); below 0.45 the top guess is unreliable.",
            "disclaimer": DISCLAIMER}


# ----------------------------------------------------------------------------------------------- full assistant
def get_session(session_id, language):
    now = time.time()
    with SESS_LOCK:
        for sid in [s for s, (_, t) in SESSIONS.items() if now - t > SESSION_TTL]:
            del SESSIONS[sid]
        if session_id:
            if session_id not in SESSIONS:
                raise HTTPException(404, "unknown or expired session_id; omit it to start a new conversation")
            SESSIONS[session_id][1] = now
            return session_id, SESSIONS[session_id][0], False
        if len(SESSIONS) >= MAX_SESSIONS:
            oldest = min(SESSIONS, key=lambda s: SESSIONS[s][1])
            del SESSIONS[oldest]
        sid = uuid.uuid4().hex
        SESSIONS[sid] = [RudraSession(BACKEND, VISION, lang_mode=language), now]
        return sid, SESSIONS[sid][0], True


def run_chat(session_id, message, language, image_path=None):
    lang = language if language in ("auto", "en", "hi", "hl") else "auto"
    sid, s, new = get_session(session_id, lang)
    if not new and language and lang != s.lang_mode:
        s.set_language(lang)
    t0 = time.time()
    replies = []
    with GPU:
        for ev in s.respond(message or "", image=image_path):
            if ev["kind"] not in ("status", "partial"):
                replies.append(ev["text"])
    r = s.p.result
    prak = None if not r else {"prakriti_code": r["code"], "dominant": DOSHA[r["main"]],
                               "sign_counts": {DOSHA[k]: v for k, v in r["tally"].items()}, "differs": r["differs"]}
    return {"session_id": sid, "new_session": new, "greeting": s.greeting() if new else None, "replies": replies,
            "reply": "\n\n".join(replies), "language": s.lang, "prakriti": prak,
            "prakriti_progress": {"topics_answered": len(s.p.slots.topics_with_answers()), "topics_total": 9},
            "seconds": round(time.time() - t0, 1), "disclaimer": DISCLAIMER}


class ChatIn(BaseModel):
    message: str = Field(..., min_length=1, max_length=4000)
    session_id: str | None = None
    language: str = "auto"


@app.post("/v1/chat", dependencies=[Depends(check_key)])
def chat(req: ChatIn):
    return run_chat(req.session_id, req.message, req.language)


@app.post("/v1/chat/image", dependencies=[Depends(check_key)])
def chat_image(image: UploadFile = File(...), message: str = Form(""), session_id: str | None = Form(None),
               language: str = Form("auto")):
    path = read_image(image)
    try:
        return run_chat(session_id or None, message, language, image_path=path)
    finally:
        os.unlink(path)


@app.delete("/v1/chat/{session_id}", dependencies=[Depends(check_key)])
def end_chat(session_id: str):
    with SESS_LOCK:
        found = SESSIONS.pop(session_id, None) is not None
    return {"deleted": found}


# ----------------------------------------------------------------------------------------------- main
def main():
    global BACKEND, VISION, API_KEY
    ap = argparse.ArgumentParser()
    ap.add_argument("--mock", action="store_true", help="fake models, no GPU")
    ap.add_argument("--host", default="127.0.0.1", help="0.0.0.0 to accept connections from other machines")
    ap.add_argument("--port", type=int, default=8000)
    ap.add_argument("--no-auth", action="store_true", help="no API key (only for local testing)")
    a = ap.parse_args()
    if not a.no_auth:
        key_file = os.path.join(HERE, ".api_key")
        API_KEY = os.environ.get("SANJEEVANI_API_KEY")
        if not API_KEY:
            if not os.path.exists(key_file):
                with open(os.open(key_file, os.O_WRONLY | os.O_CREAT, 0o600), "w") as f:
                    f.write(secrets.token_urlsafe(32))
                print(f"created a new API key in {key_file}")
            API_KEY = open(key_file).read().strip()
    if a.mock:
        from backend import MockBackend
        from classifier import MockClassifier
        BACKEND, VISION = MockBackend(), MockClassifier()
    else:
        from backend import QwenBackend
        from classifier import SkinClassifier
        BACKEND, VISION = QwenBackend(), SkinClassifier()
    uvicorn.run(app, host=a.host, port=a.port)


if __name__ == "__main__":
    main()
