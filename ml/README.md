# Sanjeevani ML · fine-tuned models, web app and model API

This folder holds the AI side of Sanjeevani. The product's web backend lives in [../backend](../backend) and its web page in [../frontend](../frontend). To connect user chat in the product to these models, see **[CHAT_API_GUIDE.md](CHAT_API_GUIDE.md)**.

Sanjeevani is a research prototype that combines two fine-tuned models:

- **Prakriti (body type):** Qwen3-8B with a LoRA adapter. The adapter was fine-tuned on doctor-labelled Prakriti interviews from the Vadu cohort, with robustness augmentation (shuffled, Hinglish, reworded and missing answers). It reads a person's 3-letter Prakriti code, for example `VPK`, from a short interview.
- **Skin:** DINOv2-base, fully fine-tuned on DermNet (23 classes). It suggests the likely condition from a photo, together with Ayurvedic treatment notes from a curated knowledge base.

Both sit behind one chat that works in English, हिन्दी and Hinglish, with a web UI and a REST API.

> Research prototype, not a medical device. Outputs are AI estimates, not diagnoses. Herbal treatment should be taken under a qualified Vaidya. Anything severe, spreading or changing needs a doctor. Emergency (India): 112.

## Accuracy (held-out tests, Nov 2026)

| Task | Test set | Result |
|---|---|---|
| Prakriti, exact 3-letter code vs the doctor | 220 held-out patients | **61.4%** [56–67], κ 0.53 (a doctor's score sheet reaches 58.2%) |
| Prakriti, Hinglish answers | same 220 | 57.6% |
| Prakriti through the chat (slot filling) | same 220 | 60.0% end to end; 97% of slots recovered |
| Skin condition from a photo | DermNet test set, 2,334 images | **72.2%** top-1, 88.1% top-3, macro-F1 0.69, AUC 0.96 |
| Urgent-referral flag (possible cancer, bullous or systemic disease) | 544 urgent images | 82% sensitivity, 8.7% false alarms |

## Setup

You need a Linux machine with an NVIDIA GPU with about 8 GB free, CUDA 12 and Python 3.11.

```bash
git clone git@github.com:DKarmakar2413/Sanjeevani.git && cd Sanjeevani/ml    # every command below runs from ml/
python -m venv .venv && source .venv/bin/activate        # or a conda env
pip install torch==2.5.1 torchvision==0.20.1 --index-url https://download.pytorch.org/whl/cu121
pip install -r requirements.txt
bash scripts/assemble_weights.sh                          # rebuilds the fine-tuned weights from weights/*.part*
```

The base model, `Qwen/Qwen3-8B` (about 16 GB), downloads from Hugging Face on the first run.

## Run

**Web app**, served at http://127.0.0.1:7861:

```bash
CUDA_VISIBLE_DEVICES=0 python chatbot/app_rudra.py
python chatbot/app_rudra.py --share --auth user:password   # adds a public *.gradio.live link, password-protected
python chatbot/app_rudra.py --mock                          # no GPU: fake models, for trying the UI
```

**REST API**, served at http://127.0.0.1:8000 with interactive docs at `/docs`. See [CHAT_API_GUIDE.md](CHAT_API_GUIDE.md) to connect it to the product, and [chatbot/API.md](chatbot/API.md) for the endpoint reference.

```bash
CUDA_VISIBLE_DEVICES=0 python chatbot/api_server.py --port 8000          # creates an API key in chatbot/.api_key
curl -s localhost:8000/v1/chat -H "X-API-Key: $(cat chatbot/.api_key)" -H "Content-Type: application/json" \
     -d '{"message": "What is my Prakriti?"}'
```

| Endpoint | Purpose |
|---|---|
| `POST /v1/prakriti` | Interview answers in, Prakriti code out, with per-dosha sign counts and an explanation |
| `POST /v1/skin` | Photo in, top-k conditions out, with Ayurvedic treatment notes and a dermatologist-referral flag |
| `POST /v1/chat`, `POST /v1/chat/image` | The full assistant, with sessions |

**Tests** run without a GPU:

```bash
for t in chatbot/tests/test_*.py; do python $t; done
```

## Layout

```
chatbot/
  app_rudra.py     Gradio web app
  ui_prism.py      lotus WebGL background and styling
  api_server.py    REST API
  rudra_engine.py  routes each message to the Prakriti thread or the skin thread
  engine.py        Prakriti interview: slot filling over 43 questionnaire fields, then the result and guidance
  skin_engine.py   skin thread: photo analysis, symptom questions, Ayurvedic advice
  backend.py       Qwen3-8B in 4-bit with the LoRA adapter
  slots.py, i18n.py, lang.py, safety.py, skin_kb.py   slot schema, translations, language detection, guardrails, skin knowledge base
  vision/classifier.py   DINOv2 skin classifier
evaluation/robustness_task/   helpers the chatbot imports: code parsing, interview rendering, guidance knowledge base
data/vadu_doctor_split/option_dosha_map.json   questionnaire option -> dosha map (no patient data)
weights/          fine-tuned weights, split into parts under 100 MB; scripts/assemble_weights.sh rebuilds them
```

## Data and privacy

The Prakriti adapter was trained on confidential patient interviews. **Keep this repository private.** Don't publish the weights without approval from the data owners.

No patient records are included in this repository. `chatbot/data/slot_stats.json` holds only aggregate statistics.
