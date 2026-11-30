# Sanjeevani

An Ayurvedic AI assistant: Prakriti (body type), lifestyle guidance and skin-photo advice, in English, हिन्दी and Hinglish.

| Folder | What it is | Start here |
|---|---|---|
| [`frontend/`](frontend) | The web page | `frontend/dev-server.mjs` |
| [`backend/`](backend) | Node.js + Express + TypeScript + MongoDB API: users, login (JWT) | [backend/README.md](backend/README.md) |
| [`ml/`](ml) | Fine-tuned models (Qwen3-8B + LoRA for Prakriti, DINOv2 for skin), their Python model API and a demo web app | [ml/README.md](ml/README.md) |

To connect user chat in the product to the models, read **[ml/CHAT_API_GUIDE.md](ml/CHAT_API_GUIDE.md)**. It covers running the model server, the API key, calls from `backend/` and response formats.

> Research prototype, not a medical device. Keep this repository private: the Prakriti model was trained on confidential patient data.
