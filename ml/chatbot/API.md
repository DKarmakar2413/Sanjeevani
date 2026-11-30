# Sanjeevani API

A REST API for Sanjeevani's fine-tuned models:

- **Qwen3-8B + LoRA:** the robustness-augmented adapter, seed 42, which reads Prakriti from an interview.
- **DINOv2-base:** fine-tuned on DermNet's 23 skin-condition classes.
- **The full assistant:** lifestyle chat, the Prakriti interview and skin advice, in English, Hindi or Hinglish.

This is a research prototype, not a medical device. Every response includes a disclaimer.

## Run the server

You need one GPU with about 8 GB free and the `ayurtech-qwen3` conda environment.

```bash
# Run the real models on a free GPU (never GPU 0 on this server)
CUDA_VISIBLE_DEVICES=1 python chatbot/api_server.py --port 8000

# Accept calls from other machines on the network
CUDA_VISIBLE_DEVICES=1 python chatbot/api_server.py --host 0.0.0.0 --port 8000

# Try the API without a GPU, using fake models and no key
python chatbot/api_server.py --mock --no-auth
```

The first start creates an API key in `chatbot/.api_key`. This file is git-ignored; keep it private. To use a key of your own, set `SANJEEVANI_API_KEY` instead.

Clients send the key with every request in the `X-API-Key` header.

Interactive documentation, where you can try every endpoint, is at `http://<host>:8000/docs`.

## Endpoints

| Method | Path | What it does | Typical time |
|---|---|---|---|
| GET | `/health` | Checks the server is up | – |
| GET | `/v1/prakriti/questions` | Lists the 9 interview questions the Prakriti model was trained on | – |
| POST | `/v1/prakriti` | Returns a Prakriti code (for example `VPK`), per-dosha sign counts and the model's explanation | ~20 s |
| POST | `/v1/skin` | Takes a photo (multipart) and returns the top-k conditions, their Ayurvedic treatment notes and a dermatologist-referral flag | <1 s |
| POST | `/v1/chat` | One turn of the full assistant; send the `session_id` back to continue the conversation | 10–60 s |
| POST | `/v1/chat/image` | The same as `/v1/chat`, with a skin photo attached | 10–60 s |
| DELETE | `/v1/chat/{session_id}` | Ends a conversation | – |

The server handles one request on the GPU at a time and queues the rest. Conversations are kept in memory and are deleted after 2 hours of inactivity or when the server restarts.

## Examples

```bash
KEY=$(cat chatbot/.api_key); URL=http://127.0.0.1:8000

# Prakriti from interview answers
curl -s $URL/v1/prakriti -H "X-API-Key: $KEY" -H "Content-Type: application/json" -d '{
  "answers": [
    {"question": "How would you describe your body build and weight?", "answer": "Thin, hard to gain weight"},
    {"question": "What is your skin like?", "answer": "Dry and rough in winter"},
    {"question": "How do you handle heat and cold, and how much do you sweat?", "answer": "I feel cold easily, sweat little"}
  ]}'
# -> {"prakriti_code": "VPK", "dominant": "Vata", "sign_counts": {...}, "explanation": "...", ...}

# Skin photo
curl -s $URL/v1/skin -H "X-API-Key: $KEY" -F image=@photo.jpg -F k=3 -F language=en

# A conversation
curl -s $URL/v1/chat -H "X-API-Key: $KEY" -H "Content-Type: application/json" \
     -d '{"message": "Mujhe raat ko neend nahi aati", "language": "auto"}'
# -> {"session_id": "...", "reply": "...", "prakriti": null, ...}
#    To continue, send the same session_id with the next message.
```

```python
import requests

URL = "http://127.0.0.1:8000"
H = {"X-API-Key": open("chatbot/.api_key").read().strip()}

r = requests.post(f"{URL}/v1/chat", headers=H, json={"message": "What is my Prakriti?"}).json()
sid = r["session_id"]
print(r["reply"])

r = requests.post(f"{URL}/v1/chat", headers=H, json={"message": "I am thin and my skin is dry", "session_id": sid}).json()
print(r["reply"], r["prakriti_progress"])

with open("photo.jpg", "rb") as f:
    print(requests.post(f"{URL}/v1/skin", headers=H, files={"image": f}).json()["predictions"][0])
```

## Accuracy

These figures are from the held-out benchmark of November 2026:

- **Prakriti:** 61.4% exact-code agreement with the doctor on 220 held-out patients (κ 0.53).
- **Skin:** 72% top-1 and 88% top-3 accuracy on the DermNet test set. When the top probability is below 0.45, the `confident` flag is `false` and the guess is unreliable.
