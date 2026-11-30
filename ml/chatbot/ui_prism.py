"""Look and feel for the Sanjeevani Gradio app: a Perplexity-style dark layout over an animated Ayurvedic WebGL background.

PRISM_JS is passed to gr.Blocks(js=...): it runs once on page load, forces dark mode and draws a slowly rotating,
breathing lotus mandala (gold-outlined petals in lotus pink and saffron, turning bead rings, a glowing bindu) over
drifting incense smoke in earth and tulsi-green tones, with rising pollen sparks, on a fixed canvas behind the app. Rendered at reduced resolution and ~30 fps; frozen on a still frame when the viewer prefers reduced
motion, and skipped entirely when WebGL is unavailable (the CSS gradient below remains).
"""
import gradio as gr

THEME = gr.themes.Base(
    primary_hue=gr.themes.colors.amber, neutral_hue=gr.themes.colors.stone,
    font=[gr.themes.GoogleFont("Inter"), "ui-sans-serif", "system-ui", "sans-serif"],
    radius_size=gr.themes.sizes.radius_lg,
).set(
    body_background_fill="transparent", body_background_fill_dark="transparent",
    body_text_color="#e8e6e3", body_text_color_dark="#e8e6e3",
    body_text_color_subdued="#9a9894", body_text_color_subdued_dark="#9a9894",
    background_fill_primary="rgba(255,255,255,0.02)", background_fill_primary_dark="rgba(255,255,255,0.02)",
    background_fill_secondary="rgba(255,255,255,0.025)", background_fill_secondary_dark="rgba(255,255,255,0.025)",
    block_background_fill="rgba(255,255,255,0.015)", block_background_fill_dark="rgba(255,255,255,0.015)",
    block_border_color="rgba(255,255,255,0.04)", block_border_color_dark="rgba(255,255,255,0.04)",
    border_color_primary="rgba(255,255,255,0.05)", border_color_primary_dark="rgba(255,255,255,0.05)",
    block_label_text_color="#9a9894", block_label_text_color_dark="#9a9894",
    block_title_text_color="#cfccc8", block_title_text_color_dark="#cfccc8",
    input_background_fill="rgba(255,255,255,0.03)", input_background_fill_dark="rgba(255,255,255,0.03)",
    input_border_color="rgba(255,255,255,0.06)", input_border_color_dark="rgba(255,255,255,0.06)",
    button_primary_background_fill="#e3a64a", button_primary_background_fill_dark="#e3a64a",
    button_primary_text_color="#1a1207", button_primary_text_color_dark="#1a1207",
    button_secondary_background_fill="rgba(255,255,255,0.03)",
    button_secondary_background_fill_dark="rgba(255,255,255,0.03)",
    button_secondary_text_color="#e8e6e3", button_secondary_text_color_dark="#e8e6e3",
    color_accent_soft="rgba(227,166,74,0.18)", color_accent_soft_dark="rgba(227,166,74,0.18)",
    link_text_color="#f0c27a", link_text_color_dark="#f0c27a",
)

CSS = """
:root { --rd-chrome: 278px; --rd-accent: #e3a64a; --rd-glass: rgba(20,17,12,0.58); --rd-line: rgba(255,255,255,0.08); }
html, body { background: radial-gradient(1200px 700px at 70% 20%, #2a1d0c 0%, #0d0b07 55%, #070605 100%) !important; }
#prism-bg { position: fixed; inset: 0; width: 100vw; height: 100vh; z-index: 0; pointer-events: none;
            opacity: .95; }
#prism-veil { position: fixed; inset: 0; z-index: 0; pointer-events: none;
              background: radial-gradient(900px 600px at 50% 40%, rgba(7,6,5,0.10), rgba(7,6,5,0.50) 72%),
                          linear-gradient(180deg, rgba(7,8,8,0.0) 50%, rgba(7,8,8,0.6) 100%); }
html, body { overflow-x: hidden; }
.gradio-container { position: relative; z-index: 1; max-width: 100vw !important;
                    box-sizing: border-box;
                    background: transparent !important; }
footer { display: none !important; }

/* sidebar */
#rd-side { background: var(--rd-glass); border: 1px solid var(--rd-line); border-radius: 18px; padding: 14px;
           backdrop-filter: blur(18px) saturate(140%); -webkit-backdrop-filter: blur(18px) saturate(140%);
           gap: 10px; }
#rd-logo { font-size: 1.7rem; font-weight: 600; letter-spacing: .02em; padding: 2px 4px 6px; }
#rd-logo p { margin: 0; }
#rd-logo .dot { color: var(--rd-accent); }
#rd-new button, button#rd-new { border-radius: 999px !important; border: 1px solid var(--rd-line) !important;
           justify-content: flex-start; font-weight: 500; }
#rd-new:hover { border-color: rgba(227,166,74,.55) !important; box-shadow: 0 0 0 3px rgba(227,166,74,.12); }
#disclaimer { font-size: .78em; opacity: .7; line-height: 1.45; }

/* hero */
#rd-hero { text-align: center; padding: 4px 0 0; background: transparent !important; border: 0 !important; }
#rd-hero h1 { font-size: clamp(2.2rem, 5vw, 3.4rem); font-weight: 500; letter-spacing: -.02em; margin: 0;
              background: linear-gradient(90deg, #f6ead6 0%, #f0c27a 45%, #a9d6a0 100%);
              -webkit-background-clip: text; background-clip: text; color: transparent; }
#rd-hero p { color: #a9a6a1; margin: 8px auto 0; max-width: 560px; font-size: .98rem; }

/* chat */
#rd-chat { background: transparent !important; border: 0 !important; }
#rd-chat .bot.message, #rd-chat .user.message { backdrop-filter: blur(14px); -webkit-backdrop-filter: blur(14px);
           border-radius: 16px !important; }
#rd-chat .bot.message { background: rgba(22,19,14,0.66) !important; border: 1px solid var(--rd-line) !important; }
#rd-chat .user.message { background: rgba(227,166,74,0.16) !important; border: 1px solid rgba(227,166,74,0.32) !important; }
#rd-chat .message .message { background: transparent !important; border: 0 !important; }

/* ask box: a glowing pill */
#rd-ask { border-radius: 26px !important; background: rgba(28,24,18,0.72) !important;
          border: 1px solid rgba(255,255,255,0.12) !important; padding: 6px 8px !important;
          backdrop-filter: blur(20px); -webkit-backdrop-filter: blur(20px);
          box-shadow: 0 10px 40px rgba(0,0,0,.45); transition: box-shadow .25s, border-color .25s; }
#rd-ask:focus-within { border-color: rgba(227,166,74,.6) !important;
          box-shadow: 0 0 0 4px rgba(227,166,74,.14), 0 10px 40px rgba(0,0,0,.45); }
#rd-ask textarea { font-size: 1rem !important; background: transparent !important; }
#rd-ask .submit-button, #rd-ask button[aria-label="Submit"] { background: var(--rd-accent) !important;
          color: #1a1207 !important; border-radius: 999px !important; }

/* suggestion chips */
#rd-chips { justify-content: center; flex-wrap: wrap; gap: 8px; background: transparent !important; }
.rd-chip, button.rd-chip { flex: 0 0 auto !important; min-width: 0 !important; width: auto !important;
          border-radius: 999px !important; padding: 6px 14px !important; font-size: .86rem !important;
          font-weight: 400 !important; background: rgba(255,255,255,0.05) !important;
          border: 1px solid var(--rd-line) !important; color: #cfccc8 !important;
          backdrop-filter: blur(10px); transition: all .2s; }
.rd-chip:hover { border-color: rgba(227,166,74,.55) !important; color: #fff !important;
          background: rgba(227,166,74,0.12) !important; }

/* one screen: nothing scrolls except the chat and the sidebar themselves */
/* scrollbars hidden everywhere; wheel, trackpad and touch scrolling still work */
* { scrollbar-width: none !important; -ms-overflow-style: none !important; }
*::-webkit-scrollbar { display: none !important; width: 0 !important; height: 0 !important; }
html, body { height: 100%; overflow: hidden !important; }
.gradio-container { height: 100dvh; padding-top: 10px !important; padding-bottom: 6px !important; }
#rd-main { gap: 8px; padding: 0 14px; max-width: 1060px; margin: 0 auto; }
#rd-side, #rd-side > div { background: rgba(14,12,9,0.72) !important; backdrop-filter: blur(18px) saturate(140%);
           -webkit-backdrop-filter: blur(18px) saturate(140%); border-color: var(--rd-line) !important; }
#rd-side { border-radius: 0 18px 18px 0; }
#rd-side .sidebar-content, #rd-side > div { overflow-y: auto; }
#rd-hero { padding: 4px 0 0 !important; }
#rd-hero h1 { font-size: clamp(1.6rem, 3.6vw, 2.6rem) !important; }
#rd-hero p { margin-top: 4px !important; font-size: .9rem !important; white-space: nowrap; overflow: hidden;
             text-overflow: ellipsis; }
#rd-chips { flex-wrap: nowrap !important; overflow-x: auto; justify-content: flex-start;
            scrollbar-width: none; padding-bottom: 2px; }
#rd-chips::-webkit-scrollbar { display: none; }
#rd-chips > :first-child { margin-left: auto !important; }  /* centred when they fit, scrollable when not */
#rd-chips > :last-child { margin-right: auto !important; }
@media (max-width: 820px) { #rd-chat { height: calc(100dvh - 330px) !important; } #rd-main { padding: 0 4px; } #rd-hero p { display: none; } }
@media (max-height: 700px) { #rd-chat { height: calc(100dvh - 236px) !important; } #rd-hero p { display: none; } }

/* ---------- near-invisible boxes: the lotus shows through; soft text shadow keeps words readable ---------- */
#rd-side, #rd-side > div { background: rgba(10,8,6,0.22) !important; border-color: rgba(255,255,255,0.03) !important;
           backdrop-filter: blur(6px) !important; -webkit-backdrop-filter: blur(6px) !important; }
#rd-side .block, #rd-side .form, #rd-side fieldset { background: transparent !important; border-color: rgba(255,255,255,0.04) !important; }
#rd-chat .bot.message { background: rgba(255,255,255,0.018) !important; border: 1px solid rgba(255,255,255,0.045) !important;
           backdrop-filter: blur(3px) !important; -webkit-backdrop-filter: blur(3px) !important; }
#rd-chat .user.message { background: rgba(227,166,74,0.055) !important; border: 1px solid rgba(227,166,74,0.16) !important;
           backdrop-filter: blur(3px) !important; -webkit-backdrop-filter: blur(3px) !important; }
#rd-chat .message, #rd-side, #rd-hero p { text-shadow: 0 1px 2px rgba(0,0,0,.85), 0 0 18px rgba(0,0,0,.65); }
#rd-ask { background: rgba(255,255,255,0.025) !important; border-color: rgba(255,255,255,0.07) !important;
          backdrop-filter: blur(5px) !important; -webkit-backdrop-filter: blur(5px) !important; box-shadow: none !important; }
.rd-chip, button.rd-chip { background: rgba(255,255,255,0.02) !important; border-color: rgba(255,255,255,0.06) !important;
          backdrop-filter: none !important; }
#rd-chat button, #rd-chat .icon-button-wrapper, #rd-chat .message-buttons { opacity: .25; transition: opacity .25s; }
#rd-chat button:hover, #rd-chat .message-row:hover button, #rd-chat .icon-button-wrapper:hover { opacity: .9; }

/* ---------- typography ---------- */
#rd-hero h1, #rd-logo { font-family: "Cormorant Garamond", "Playfair Display", Georgia, serif !important; }
#rd-hero h1 { font-weight: 600 !important; letter-spacing: .005em !important; font-size: clamp(1.9rem, 4.2vw, 3.1rem) !important; }
#rd-logo { font-size: 2rem !important; font-weight: 600; }

/* ---------- motion ---------- */
@property --rd-ang { syntax: "<angle>"; inherits: false; initial-value: 0deg; }
@keyframes rd-rise { from { opacity: 0; transform: translateY(10px) scale(.985); filter: blur(5px); }
                     to   { opacity: 1; transform: none; filter: none; } }
@keyframes rd-fade { from { opacity: 0; transform: translateY(6px); } to { opacity: 1; transform: none; } }
@keyframes rd-sheen { 0% { background-position: 0% 50%; } 100% { background-position: 200% 50%; } }
@keyframes rd-spin { to { --rd-ang: 360deg; } }
@keyframes rd-glow { 0%, 100% { opacity: .55; } 50% { opacity: 1; } }
@keyframes rd-breathe { 0%, 100% { text-shadow: 0 0 0 rgba(240,194,122,0); } 50% { text-shadow: 0 0 14px rgba(240,194,122,.55); } }

#rd-chat .message-row { animation: rd-rise .55s cubic-bezier(.2,.7,.2,1) both; }
#rd-hero h1 { background: linear-gradient(90deg, #f6ead6, #f0c27a, #e9a0a8, #a9d6a0, #f0c27a, #f6ead6) !important;
              background-size: 200% 100% !important; -webkit-background-clip: text !important; background-clip: text !important;
              animation: rd-sheen 14s linear infinite, rd-fade .9s ease-out both; }
#rd-hero p { animation: rd-fade .9s .15s ease-out both; }
#rd-logo .dot { display: inline-block; animation: rd-breathe 4.2s ease-in-out infinite; }
#rd-side > div > * { animation: rd-fade .6s ease-out both; }
#rd-side > div > *:nth-child(2) { animation-delay: .06s; } #rd-side > div > *:nth-child(3) { animation-delay: .12s; }
#rd-side > div > *:nth-child(4) { animation-delay: .18s; } #rd-side > div > *:nth-child(5) { animation-delay: .24s; }
#rd-side > div > *:nth-child(6) { animation-delay: .30s; }
.rd-chip { animation: rd-fade .6s ease-out both; transition: transform .25s, background .25s, border-color .25s, color .25s !important; }
.rd-chip:nth-child(2) { animation-delay: .1s; } .rd-chip:nth-child(3) { animation-delay: .2s; } .rd-chip:nth-child(4) { animation-delay: .3s; }
.rd-chip:hover { transform: translateY(-2px); }
#rd-ask { position: relative; isolation: isolate; animation: rd-fade .8s .1s ease-out both; }
#rd-ask::before { content: ""; position: absolute; inset: -1px; border-radius: inherit; padding: 1px; pointer-events: none;
                  background: conic-gradient(from var(--rd-ang), transparent 0 62%, rgba(240,194,122,.85) 76%,
                              rgba(233,160,168,.6) 82%, transparent 92%);
                  -webkit-mask: linear-gradient(#000 0 0) content-box, linear-gradient(#000 0 0);
                  -webkit-mask-composite: xor; mask-composite: exclude;
                  animation: rd-spin 7s linear infinite, rd-glow 3.5s ease-in-out infinite; }
#rd-ask:focus-within::before { animation-duration: 2.8s, 1.6s; }
#rd-ask .submit-button, #rd-ask button[aria-label="Submit"] { transition: transform .2s, box-shadow .2s; }
#rd-ask .submit-button:hover, #rd-ask button[aria-label="Submit"]:hover { transform: scale(1.08);
          box-shadow: 0 0 18px rgba(227,166,74,.55); }
#rd-new { transition: all .25s !important; }
/* once the chips are gone the chat takes their space (Gradio removes the hidden row from the page) */
#rd-chat { transition: height .45s cubic-bezier(.2,.7,.2,1); }
#rd-main:not(:has(#rd-chips)) #rd-chat { height: calc(100dvh - 244px) !important; }
@media (max-width: 820px) { #rd-main:not(:has(#rd-chips)) #rd-chat { height: calc(100dvh - 284px) !important; } }
@media (max-height: 700px) { #rd-main:not(:has(#rd-chips)) #rd-chat { height: calc(100dvh - 208px) !important; } }
@media (prefers-reduced-motion: reduce) {
  *, *::before { animation: none !important; transition: none !important; }
}
"""

HEAD = ('<link rel="preconnect" href="https://fonts.googleapis.com">'
        '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@500;600&display=swap">')

PRISM_JS = r"""
() => {
  document.body.classList.add('dark');
  // phones: start with the sidebar folded away so the chat has the whole screen
  if (innerWidth < 820) setTimeout(() => { const t = document.querySelector('#rd-side.open .toggle-button');
    if (t) t.click(); }, 400);
  if (document.getElementById('prism-bg')) return;
  const cv = document.createElement('canvas'); cv.id = 'prism-bg';
  const veil = document.createElement('div'); veil.id = 'prism-veil';
  document.body.prepend(veil); document.body.prepend(cv);
  const gl = cv.getContext('webgl', {antialias: false, alpha: false, powerPreference: 'low-power'});
  if (!gl) { cv.remove(); return; }
  const vs = `attribute vec2 p; void main(){ gl_Position = vec4(p, 0., 1.); }`;
  const fs = `
precision highp float;
uniform vec2 R; uniform float T; uniform vec2 M;
const float TAU = 6.2831853;
float hash(vec2 p){ return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }
float noise(vec2 p){ vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f);
  return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), f.x), f.y); }
float fbm(vec2 p){ float v = 0.0, a = 0.5; for (int i = 0; i < 5; i++) { v += a * noise(p); p *= 2.03; a *= 0.5; } return v; }
// radius of a ring of n pointed lotus petals at angle th
float petal(float th, float n, float rin, float rout, float sharp){
  float a = abs(fract(th * n / TAU) - 0.5) * 2.0;             // 0 at the petal tip, 1 between petals
  return mix(rin, rout, pow(max(1.0 - a * a, 0.0), sharp));
}
float line(float r, float f, float w){ return w / (abs(r - f) + w); }
void main(){
  vec2 uv = (gl_FragCoord.xy - 0.5 * R) / R.y;
  if (R.x > R.y * 1.2) uv.x -= 0.12;                          // sit behind the chat column on wide screens
  uv += M * 0.03;                                              // gentle parallax
  vec3 gold = vec3(1.0, 0.74, 0.32), saffron = vec3(0.98, 0.52, 0.16), lotus = vec3(0.93, 0.42, 0.55),
       tulsi = vec3(0.30, 0.62, 0.36);
  // incense-smoke backdrop: deep earth brown drifting into tulsi green
  vec2 q = uv * 2.2 + vec2(0.0, -T * 0.035);
  float sm = fbm(q + fbm(q + T * 0.02) * 1.6);
  vec3 col = mix(vec3(0.030, 0.022, 0.014), vec3(0.045, 0.085, 0.050), sm);
  col += tulsi * 0.05 * smoothstep(0.55, 0.9, sm);
  // the lotus mandala, breathing slowly (one breath ~ 10 s)
  float br = 1.0 + 0.035 * sin(T * 0.63);
  vec2 p = uv * 1.25 / br;
  float r = length(p), th = atan(p.y, p.x);
  float rotA = T * 0.045, rotB = -T * 0.03;
  float p1 = petal(th + rotA, 8.0, 0.07, 0.30, 0.55);
  float p2 = petal(th + rotA + TAU / 16.0, 8.0, 0.08, 0.22, 0.6);
  float p3 = petal(th + rotB, 16.0, 0.30, 0.44, 0.7);
  float p4 = petal(th - rotB * 0.5, 32.0, 0.48, 0.56, 0.8);
  // soft petal fills: lotus pink at the base fading to saffron at the tips
  float in1 = smoothstep(p1 + 0.004, p1 - 0.02, r), in2 = smoothstep(p2 + 0.004, p2 - 0.02, r);
  vec3 fill = mix(lotus, saffron, smoothstep(0.05, 0.30, r));
  col += fill * (0.10 * in1 + 0.08 * in2) * (0.7 + 0.3 * sin(T * 0.63));
  // glowing gold outlines
  col += gold * (0.55 * line(r, p1, 0.004) + 0.40 * line(r, p2, 0.003)) * step(0.06, r);
  col += saffron * 0.30 * line(r, p3, 0.003) * step(0.29, r);
  col += gold * 0.14 * line(r, p4, 0.0025) * step(0.47, r);
  // mandala rings with turning beads
  col += gold * 0.22 * line(r, 0.60, 0.0018) + gold * 0.12 * line(r, 0.645, 0.0015);
  float bead = th - T * 0.02; float k = TAU / 48.0;
  vec2 bp = vec2(cos(floor(bead / k + 0.5) * k + T * 0.02), sin(floor(bead / k + 0.5) * k + T * 0.02)) * 0.6225;
  col += gold * 0.0006 / (dot(p - bp, p - bp) + 0.0005);
  // bindu: the warm centre point
  col += saffron * 0.012 / (r * r * 6.0 + 0.012) * 0.25 + gold * 0.003 / (r + 0.01);
  // rising pollen / diya sparks
  for (int l = 0; l < 2; l++) {
    float fl = float(l);
    vec2 g = uv * (7.0 + fl * 5.0) + vec2(fl * 3.1, T * (0.18 + fl * 0.1));
    vec2 id = floor(g), f = fract(g) - 0.5;
    float h = hash(id + fl * 17.0);
    if (h > 0.55) {
      vec2 o = (vec2(hash(id + 3.3), hash(id + 7.7)) - 0.5) * 0.7;
      o.x += 0.15 * sin(T * 0.7 + h * 20.0);
      float d = length(f - o);
      float tw = 0.6 + 0.4 * sin(T * (1.0 + h * 2.0) + h * 40.0);
      col += mix(gold, tulsi, step(0.85, h)) * smoothstep(0.07, 0.0, d) * 0.35 * tw * (1.0 - fl * 0.4);
    }
  }
  col *= smoothstep(1.6, 0.2, length(uv));                     // vignette
  col = col / (1.0 + col * 0.6);
  col += (hash(gl_FragCoord.xy + fract(T) * 97.0) - 0.5) * 0.03;  // grain
  gl_FragColor = vec4(max(col, 0.0), 1.0);
}`;
  const sh = (type, src) => { const s = gl.createShader(type); gl.shaderSource(s, src); gl.compileShader(s);
    if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) { console.warn(gl.getShaderInfoLog(s)); return null; } return s; };
  const v = sh(gl.VERTEX_SHADER, vs), f = sh(gl.FRAGMENT_SHADER, fs);
  if (!v || !f) { cv.remove(); return; }
  const pr = gl.createProgram(); gl.attachShader(pr, v); gl.attachShader(pr, f); gl.linkProgram(pr); gl.useProgram(pr);
  const b = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, b);
  gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
  const loc = gl.getAttribLocation(pr, 'p'); gl.enableVertexAttribArray(loc); gl.vertexAttribPointer(loc, 2, gl.FLOAT, false, 0, 0);
  const uR = gl.getUniformLocation(pr, 'R'), uT = gl.getUniformLocation(pr, 'T'), uM = gl.getUniformLocation(pr, 'M');
  const scale = 0.5;                                            // half resolution: cheap, and the glow hides it
  const resize = () => { cv.width = Math.max(1, innerWidth * scale); cv.height = Math.max(1, innerHeight * scale);
    gl.viewport(0, 0, cv.width, cv.height); };
  addEventListener('resize', resize); resize();
  let mx = 0, my = 0, tx = 0, ty = 0;
  addEventListener('pointermove', e => { tx = e.clientX / innerWidth - 0.5; ty = e.clientY / innerHeight - 0.5; });
  const still = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const t0 = performance.now(); let last = 0;
  const frame = now => {
    if (!still) requestAnimationFrame(frame);
    if (document.hidden || now - last < 33) return; last = now; // ~30 fps, paused in background tabs
    mx += (tx - mx) * 0.04; my += (ty - my) * 0.04;
    gl.uniform2f(uR, cv.width, cv.height); gl.uniform1f(uT, still ? 12.0 : (now - t0) / 1000);
    gl.uniform2f(uM, mx, my); gl.drawArrays(gl.TRIANGLES, 0, 3);
  };
  requestAnimationFrame(frame);
}
"""

HERO = """<div id="rd-hero-inner"><h1>What can Sanjeevani help with?</h1>
<p>Ayurveda, food, sleep and stress · find your Prakriti · attach a skin photo — English, हिन्दी or Hinglish</p></div>"""

CHIPS = [
    "What is my Prakriti?",
    "What should a Pitta person eat in summer?",
    "Mujhe raat ko neend nahi aati, kya karun?",
    "मुझे तनाव बहुत रहता है, क्या करूँ?",
]
