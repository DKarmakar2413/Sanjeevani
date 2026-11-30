# Connecting Sanjeevani's models to user chat

This guide shows how to let signed-in Sanjeevani users chat with the fine-tuned models. It covers:

- starting the model server and finding its API key;
- calling the model server from `backend/`;
- the frontend calls and what each response contains.

Endpoint reference: [chatbot/API.md](chatbot/API.md). Model setup and accuracy: [README.md](README.md).

## How the pieces fit

```
 Browser (frontend/)          Node backend (backend/)                 Model server (ml/, Python, GPU)
 ───────────────────          ───────────────────────                 ───────────────────────────────
 user types or sends a  ──►   POST /api/v1/chat                ──►    POST /v1/chat        (Qwen3-8B + LoRA,
 photo, with JWT              requireAuth (JWT)                       POST /v1/chat/image   DINOv2 skin model)
                              adds X-API-Key: ML_API_KEY              POST /v1/prakriti
 shows the reply      ◄──     remembers each user's session_id  ◄──   POST /v1/skin
```

**The model API key is a server secret.** Only `backend/` sends it. It must never reach the browser, the frontend code or git. Users sign in with their normal JWT, and the backend talks to the model server on their behalf.

## 1. Start the model server

You need a machine with an NVIDIA GPU with about 8 GB free; on the team server, use any GPU except GPU 0. You also need Python 3.11. Run once:

```bash
cd ml
pip install torch==2.5.1 torchvision==0.20.1 --index-url https://download.pytorch.org/whl/cu121
pip install -r requirements.txt
bash scripts/assemble_weights.sh            # rebuilds the fine-tuned weights from weights/*.part*
```

Then start it:

```bash
cd ml
CUDA_VISIBLE_DEVICES=1 python chatbot/api_server.py --host 0.0.0.0 --port 8000
```

- The first start downloads the Qwen3-8B base model (about 16 GB). Loading then takes 1–3 minutes.
- Use `--host 127.0.0.1` (the default) when the Node backend runs on the same machine. Use `--host 0.0.0.0` only when the backend is elsewhere on a private network, and put it behind a firewall.
- To develop without a GPU, run `python chatbot/api_server.py --mock`. Fake models give instant, fixed replies, so you can build the backend and UI against it.

## 2. The API key

On first start the server creates a random key in **`ml/chatbot/.api_key`**. That file is git-ignored and readable only by its owner.

```bash
cat ml/chatbot/.api_key              # read it
```

To choose the key yourself, set an environment variable instead. It takes priority over the file:

```bash
SANJEEVANI_API_KEY="$(openssl rand -base64 32)" python chatbot/api_server.py
```

To change the key, delete `ml/chatbot/.api_key` (or change `SANJEEVANI_API_KEY`), restart the server, then update the backend's `.env`.

Every request except `GET /health` must carry the key in the `X-API-Key` header:

```bash
KEY=$(cat ml/chatbot/.api_key)
curl -s http://127.0.0.1:8000/health
curl -s http://127.0.0.1:8000/v1/chat -H "X-API-Key: $KEY" -H "Content-Type: application/json" \
     -d '{"message": "Namaste, what can you do?"}'
```

A missing or wrong key returns `401 {"detail": "missing or wrong X-API-Key"}`.

You can also try every endpoint in the browser at `http://<model-server>:8000/docs`. Click **Authorize** and paste the key.

## 3. Call the model server from the Node backend

### 3.1 Settings

Add these to `backend/.env`, and to `.env.example` without the real key:

```bash
ML_API_URL=http://127.0.0.1:8000
ML_API_KEY=<contents of ml/chatbot/.api_key>
ML_TIMEOUT_MS=120000        # a chat turn takes 10–60 s, sometimes more
```

Then add them to the zod schema in `backend/src/config/env.ts`:

```ts
ML_API_URL: z.string().url().default('http://127.0.0.1:8000'),
ML_API_KEY: z.string().min(16, 'ML_API_KEY is required'),
ML_TIMEOUT_MS: z.coerce.number().int().positive().default(120000),
```

### 3.2 A small client: `backend/src/modules/chat/ml-client.ts`

Node 24 has `fetch`, `FormData` and `Blob` built in, so no extra packages are needed.

```ts
import { env } from '../../config/env.js';
import { HttpError } from '../../lib/http-error.js';

export interface MlChatResponse {
  session_id: string;          // send back on the next turn
  new_session: boolean;
  greeting: string | null;     // the welcome text, only on the first turn
  replies: string[];           // one or more Markdown messages for this turn
  reply: string;               // the same, joined with blank lines
  language: 'en' | 'hi' | 'hl';
  prakriti: null | {           // set once the Prakriti interview is complete
    prakriti_code: string;     // e.g. "VPK"
    dominant: 'Vata' | 'Pitta' | 'Kapha';
    sign_counts: Record<string, number>;
    differs: boolean;
  };
  prakriti_progress: { topics_answered: number; topics_total: number };
  seconds: number;
  disclaimer: string;
}

async function call<T>(path: string, init: RequestInit): Promise<T> {
  let res: Response;
  try {
    res = await fetch(`${env.ML_API_URL}${path}`, {
      ...init,
      headers: { 'X-API-Key': env.ML_API_KEY, ...(init.headers ?? {}) },
      signal: AbortSignal.timeout(env.ML_TIMEOUT_MS),
    });
  } catch {
    throw new HttpError(503, 'The Sanjeevani model server is not reachable', 'ML_UNAVAILABLE');
  }
  if (!res.ok) {
    const body = (await res.json().catch(() => ({}))) as { detail?: string };
    throw new HttpError(res.status === 401 ? 502 : res.status, body.detail ?? 'Model server error', 'ML_ERROR');
  }
  return (await res.json()) as T;
}

export function mlChat(message: string, sessionId?: string | null, language = 'auto') {
  return call<MlChatResponse>('/v1/chat', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ message, session_id: sessionId ?? null, language }),
  });
}

export function mlChatImage(image: Blob, filename: string, message = '', sessionId?: string | null, language = 'auto') {
  const form = new FormData();
  form.append('image', image, filename);
  form.append('message', message);
  form.append('language', language);
  if (sessionId) form.append('session_id', sessionId);
  return call<MlChatResponse>('/v1/chat/image', { method: 'POST', body: form });
}
```

`HttpError` is the backend's own class in `backend/src/lib/http-error.ts`, called as `(status, message, code)`; its error handler turns it into `{ error: { code, message } }`. A wrong model key is mapped to `502` on purpose, because it's a server misconfiguration and not the user's fault.

### 3.3 A route for the frontend: `backend/src/modules/chat/chat.routes.ts`

Each user's model `session_id` must be remembered between messages. The simplest place is a field on the user, or a small `ChatSession` collection in MongoDB. The example below uses an in-memory `Map` to stay short. That's fine for one backend process, but sessions are lost on restart.

```ts
import { Router } from 'express';
import { z } from 'zod';
import { requireAuth } from '../../middlewares/require-auth.js';
import { mlChat } from './ml-client.js';

const sessions = new Map<string, string>(); // userId -> model session_id (store in MongoDB in production)
const ChatBody = z.object({
  message: z.string().min(1).max(4000),
  language: z.enum(['auto', 'en', 'hi', 'hl']).default('auto'),
  newConversation: z.boolean().default(false),
});

export const chatRouter = Router();

chatRouter.post('/', requireAuth, async (req, res, next) => {
  try {
    const { message, language, newConversation } = ChatBody.parse(req.body);
    const userId = req.auth!.userId;            // set by requireAuth from the JWT
    let sid = newConversation ? null : sessions.get(userId) ?? null;

    let out;
    try {
      out = await mlChat(message, sid, language);
    } catch (err) {
      // the model server forgets a session after 2 h of inactivity or a restart: start a new one
      if ((err as { status?: number }).status === 404) out = await mlChat(message, null, language);
      else throw err;
    }
    sessions.set(userId, out.session_id);
    res.json({
      greeting: out.greeting,
      replies: out.replies,                      // Markdown
      prakriti: out.prakriti,
      progress: out.prakriti_progress,
      disclaimer: out.disclaimer,
    });
  } catch (err) {
    next(err);
  }
});
```

Mount it in `backend/src/routes.ts` with `apiRouter.use('/chat', chatRouter);`. Users then call `POST /api/v1/chat`.

For photos, add a `POST /api/v1/chat/image` route the same way. Read the upload with `multer` (memory storage, 10 MB limit), then call `mlChatImage(new Blob([file.buffer], { type: file.mimetype }), file.originalname, req.body.message, sid)`.

### 3.4 Calling it from the frontend

```js
const r = await fetch('/api/v1/chat', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json', Authorization: `Bearer ${accessToken}` },
  body: JSON.stringify({ message: text, language: 'auto' }),   // newConversation: true for a "New chat" button
});
const data = await r.json();
// show data.greeting (first turn only), then every item of data.replies as a bot bubble
```

- **Replies are Markdown** (bold, lists, small headings). Render them with a Markdown library and sanitise the HTML, for example with `marked` and `DOMPurify`.
- **A turn can take 10–60 s**, and Hindi or the final Prakriti result can take longer. Show a typing indicator and don't time out in the browser before the backend does.
- **One request runs on the GPU at a time.** Other users' messages wait in a queue, so with many users at once replies slow down. For more users, run more model servers on different GPUs behind a load balancer. Each session lives on one server, so route a user to the same server every time.

## 4. What users can do in the chat

The single `/v1/chat` endpoint routes each message automatically:

| The user… | Sanjeevani… |
|---|---|
| asks about food, sleep, stress, seasons or herbs | answers in their language (English, हिन्दी or Hinglish, detected per message, or fixed with `language`) |
| asks "What is my Prakriti?" or answers questions about body and habits | runs a short interview over 9 topics (`prakriti_progress` counts them). After about 6 topics it returns the result in `prakriti`, with personalised diet and routine advice |
| sends a skin photo (`/v1/chat/image`) or describes a skin problem | names the likely condition, asks a few symptom questions, and gives Ayurvedic advice. For conditions that could be serious it tells the user to see a dermatologist |
| writes something urgent (chest pain, suicidal thoughts and similar) | replies with emergency guidance (112) instead of advice |

## 5. Direct model endpoints (no conversation)

Use these for forms rather than chat:

- **`POST /v1/prakriti`** sends interview answers and gets back the Prakriti code from the fine-tuned Qwen3-8B adapter.
  - It takes `{"answers": [{"question": "...", "answer": "..."}]}`.
  - Get the 9 trained questions from `GET /v1/prakriti/questions` and use them as written.
  - It returns `prakriti_code`, `dominant`, `sign_counts` and `explanation`. It takes about 20 s.
- **`POST /v1/skin`** sends a photo as multipart (`image`, optional `k` and `language`) and returns the top conditions from the DINOv2 model.
  - Each condition comes with its probability and Ayurvedic treatment notes.
  - Two flags come back as well, `confident` and `refer_to_dermatologist`. It takes under 1 s.

## 6. Errors

| Status | Meaning | What the backend should do |
|---|---|---|
| 401 | Missing or wrong `X-API-Key` | Fix `ML_API_KEY` in `backend/.env`; this is a configuration error |
| 404 | Unknown or expired `session_id` | Retry without `session_id` to start a new conversation |
| 413 / 415 | Image over 10 MB / not an image | Tell the user to send a JPEG or PNG under 10 MB |
| 422 | Invalid input (empty message, unreadable image) | Show the `detail` text |
| 502 | The model gave no Prakriti code | Ask for fuller answers |
| 503 (from the backend) | Model server down or timed out | "Sanjeevani is busy, please try again" |

## 7. Safety and privacy

- Show the `disclaimer` text in the chat UI. Sanjeevani is a research prototype, not a medical device, and its skin and Prakriti results are estimates.
- The model server keeps conversations in memory only. It deletes them after 2 hours of inactivity, on `DELETE /v1/chat/{session_id}`, or on restart, and writes no chat text to disk. If the backend stores chats in MongoDB, treat them as health data: restrict access and don't log message text.
- The Prakriti adapter was trained on confidential patient data. Keep this repository private.
