"""Gradio UI for Sanjeevani: Prakriti / lifestyle chat and skin photo analysis in one chatbot.

    bash chatbot/run_rudra.sh               # real models, a free GPU among 1-6, http://127.0.0.1:7861
    bash chatbot/run_rudra.sh --share       # plus a public *.gradio.live link (password: chatbot/.share_auth)
    python chatbot/app_rudra.py --mock      # no GPU
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "vision"))

import gradio as gr  # noqa: E402

from i18n import LANG_NAMES  # noqa: E402
from rudra_engine import RudraSession  # noqa: E402
from ui_prism import CHIPS, CSS, HEAD, HERO, PRISM_JS, THEME  # noqa: E402

LANG_CHOICES = [("Auto", "auto")] + [(v, k) for k, v in LANG_NAMES.items()]
BACKEND = VISION = None
CHIPS_OFF = gr.update(visible=False)  # the suggestion chips go once the conversation starts


def side(s):
    return s.panel() if s else ("_No photo yet._", "_No signs recorded yet._")


def on_send(msg, lang, s, chat):
    if s is None:  # created lazily: gr.State deep-copies its default
        s = RudraSession(BACKEND, VISION, lang_mode=lang)
    text = (msg or {}).get("text", "") or ""
    files = (msg or {}).get("files", []) or []
    image = files[-1] if files else None
    if image is None and not text.strip():
        yield None, s, chat, *side(s), gr.update()
        return
    if image:
        chat = chat + [{"role": "user", "content": {"path": image}}]
    if text.strip():
        chat = chat + [{"role": "user", "content": text}]
    yield None, s, chat, *side(s), CHIPS_OFF
    temp = False
    for ev in s.respond(text, image=image):
        if temp:
            chat = chat[:-1]
        chat = chat + [{"role": "assistant", "content": ev["text"]}]
        temp = ev["kind"] in ("status", "partial")
        yield None, s, chat, *side(s), CHIPS_OFF


def on_lang(lang, s, chat):
    if s is None:
        s = RudraSession(BACKEND, VISION, lang_mode=lang)
    s.set_language(lang)
    if s.turns == 0 and len(chat) == 1:
        chat = [{"role": "assistant", "content": s.greeting()}]
    return s, chat


def on_restart(lang):
    s = RudraSession(BACKEND, VISION, lang_mode=lang)
    return s, [{"role": "assistant", "content": s.greeting()}], *side(s), gr.update(visible=True)


def build():
    with gr.Blocks(title="Sanjeevani · Ayurvedic guide", css=CSS, theme=THEME, js=PRISM_JS, head=HEAD) as demo:
        state = gr.State(None)
        with gr.Sidebar(open=True, width=290, elem_id="rd-side"):  # its own scroll; folds away on phones
            gr.HTML('<div id="rd-logo">sanjeevani<span class="dot">.</span></div>')
            restart = gr.Button("＋  New thread", elem_id="rd-new", variant="secondary")
            lang = gr.Radio(LANG_CHOICES, value="auto", label="Language / भाषा")
            panel = gr.Markdown("_No photo yet._")
            with gr.Accordion("Prakriti signs read from your messages", open=False):
                detail = gr.Markdown("_No signs recorded yet._")
            gr.Markdown("Research prototype. AI estimate from a photo, not a diagnosis. Herbal treatment should "
                        "be taken under a qualified Vaidya; see a doctor for anything severe, spreading or "
                        "changing. Emergency: **112**.", elem_id="disclaimer")
        with gr.Column(elem_id="rd-main"):
            gr.HTML(HERO, elem_id="rd-hero")  # the heading stays for the whole chat
            chat = gr.Chatbot(value=[{"role": "assistant", "content": RudraSession(None, None).greeting()}],
                              type="messages", height="calc(100dvh - var(--rd-chrome))", show_label=False, elem_id="rd-chat",
                              show_copy_button=True, layout="bubble")
            box = gr.MultimodalTextbox(file_types=["image"], file_count="single", show_label=False,
                                       placeholder="Ask anything, or attach a photo 📎 / फ़ोटो लगाएँ / photo lagayein…",
                                       sources=["upload"], elem_id="rd-ask")
            with gr.Row(elem_id="rd-chips") as chips:
                chip_btns = [gr.Button(c, size="sm", elem_classes="rd-chip") for c in CHIPS]
        outs = [box, state, chat, panel, detail, chips]
        box.submit(on_send, [box, lang, state, chat], outs, concurrency_limit=1)
        for b, c in zip(chip_btns, CHIPS):
            b.click(lambda c=c: {"text": c, "files": []}, None, box).then(
                on_send, [box, lang, state, chat], outs, concurrency_limit=1)
        lang.change(on_lang, [lang, state, chat], [state, chat])
        restart.click(on_restart, [lang], [state, chat, panel, detail, chips])
    return demo


def main():
    global BACKEND, VISION
    ap = argparse.ArgumentParser()
    ap.add_argument("--mock", action="store_true")
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--port", type=int, default=7861)
    ap.add_argument("--share", action="store_true", help="public *.gradio.live link")
    ap.add_argument("--auth", default=os.environ.get("RUDRA_AUTH"), help="user:password required to open the app")
    a = ap.parse_args()
    if a.mock:
        from backend import MockBackend
        from classifier import MockClassifier
        BACKEND, VISION = MockBackend(), MockClassifier()
    else:
        from backend import QwenBackend
        from classifier import SkinClassifier
        BACKEND, VISION = QwenBackend(), SkinClassifier()
    auth = tuple(a.auth.split(":", 1)) if a.auth else None
    build().queue(default_concurrency_limit=1, max_size=20).launch(
        server_name=a.host, server_port=a.port, share=a.share, auth=auth, max_file_size="10mb",
        auth_message="Sanjeevani · Ayurvedic guide (research prototype). Enter the username and password you were given.")


if __name__ == "__main__":
    main()
