
# Make backend package discoverable
import sys, os
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
PARENT_DIR = os.path.abspath(os.path.join(CURRENT_DIR, ".."))
if PARENT_DIR not in sys.path:
    sys.path.append(PARENT_DIR)

# Imports
import streamlit as st
import time
import datetime
import json
import io
import zipfile
import random
from PIL import Image, ImageDraw, ImageFont
import pandas as pd

# Backend modules (must exist)
import backend.gemini_client as gemini_client
import backend.pdf_reader as pdf_reader
import backend.prompts as prompts
from backend.db import (
    init_db,
    save_flashcard,
    get_all_flashcards,
    search_similar,
    save_pomodoro,
    get_pomodoro_stats,
)

# Initialize DB
init_db()

# ---------------- Session state initialization (must be BEFORE use) ----------------
if "theme" not in st.session_state:
    st.session_state.theme = "dark"

if "flashcards_list" not in st.session_state:
    st.session_state.flashcards_list = None   # lazy-load

if "current_card_idx" not in st.session_state:
    st.session_state.current_card_idx = 0

if "flash_progress" not in st.session_state:
    st.session_state.flash_progress = {}

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

# ---------------- Theme CSS injection ----------------
def inject_css(theme: str):
    if theme == "dark":
        css = """
        <style>
        :root { --bg:#0b1220; --card:#0f1720; --text:#e6eef8; --accent:#4fc3f7; }
        .stApp { background:var(--bg); color:var(--text); }
        .card { background:var(--card); padding:14px; border-radius:10px; border:1px solid #1f2937; }
        .flashcard-container { perspective:1000px; }
        .flashcard { width:100%; height:240px; position:relative; transform-style:preserve-3d; transition:0.6s; cursor:pointer; }
        .flashcard.flip { transform:rotateY(180deg); }
        .flashcard-side { position:absolute; width:100%; height:100%; backface-visibility:hidden; border-radius:10px; padding:12px; box-sizing:border-box; }
        .flashcard-front { background:linear-gradient(180deg,#0f1724,#112131); color:#eaf6ff; }
        .flashcard-back { background:linear-gradient(180deg,#0b3d2e,#0b2d20); transform:rotateY(180deg); color:#eaffea; }
        .small-muted { color:#9aa4b2; font-size:0.9rem; }
        </style>
        """
    else:
        css = """
        <style>
        :root { --bg:#f8fafc; --card:#ffffff; --text:#0b1220; --accent:#2563eb; }
        .stApp { background:var(--bg); color:var(--text); }
        .card { background:var(--card); padding:14px; border-radius:10px; border:1px solid #e6eef8; }
        .flashcard-container { perspective:1000px; }
        .flashcard { width:100%; height:240px; position:relative; transform-style:preserve-3d; transition:0.6s; cursor:pointer; }
        .flashcard.flip { transform:rotateY(180deg); }
        .flashcard-side { position:absolute; width:100%; height:100%; backface-visibility:hidden; border-radius:10px; padding:12px; box-sizing:border-box; }
        .flashcard-front { background:linear-gradient(180deg,#eef3ff,#ffffff); color:#0b1220; }
        .flashcard-back { background:linear-gradient(180deg,#e3ffe9,#f0fff4); transform:rotateY(180deg); color:#0b1220; }
        .small-muted { color:#666; font-size:0.9rem; }
        </style>
        """
    st.markdown(css, unsafe_allow_html=True)

# Inject initial CSS
inject_css(st.session_state.theme)

# ---------------- Utility: text wrapping using font.getbbox() ----------------
def text_wrap(text: str, font: ImageFont.FreeTypeFont, max_width: int):
    words = text.split()
    lines = []
    cur = ""
    for w in words:
        test = cur + (" " if cur else "") + w
        bbox = font.getbbox(test)
        width = bbox[2] - bbox[0]
        if width <= max_width:
            cur = test
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines

# ---------------- PNG generation (cached) ----------------
@st.cache_data(show_spinner=False)
def generate_png_bytes(question: str, answer: str, width=1000, height=600, font_size=32):
    """
    Create a PNG flashcard (Style 1). Cached to avoid recomputing.
    """
    try:
        font = ImageFont.truetype("arial.ttf", font_size)
        hfont = ImageFont.truetype("arial.ttf", int(font_size*0.8))
    except Exception:
        font = ImageFont.load_default()
        hfont = ImageFont.load_default()

    img = Image.new("RGB", (width, height), (17,24,39))
    draw = ImageDraw.Draw(img)
    pad = 36

    # header
    draw.rectangle([pad, pad, width-pad, pad+64], fill=(31,49,97))
    draw.text((pad+18, pad+18), "❓ Question", font=hfont, fill=(245,250,255))

    # question area
    q_top = pad + 90
    q_lines = text_wrap(question, font, width - pad*2 - 20)
    y = q_top
    for line in q_lines:
        draw.text((pad+12, y), line, font=font, fill=(236,240,241))
        bbox = font.getbbox(line)
        line_h = bbox[3] - bbox[1]
        y += line_h + 8

    # divider + answer header
    div_y = y + 14
    draw.line([(pad, div_y), (width-pad, div_y)], fill=(60,60,60), width=2)
    ah = div_y + 14
    draw.rectangle([pad, ah, width-pad, ah+56], fill=(20,100,60))
    draw.text((pad+18, ah+12), "💡 Answer", font=hfont, fill=(245,255,240))

    # answer
    a_top = ah + 72
    a_lines = text_wrap(answer, font, width - pad*2 - 20)
    y = a_top
    for line in a_lines:
        draw.text((pad+12, y), line, font=font, fill=(229,231,233))
        bbox = font.getbbox(line)
        line_h = bbox[3] - bbox[1]
        y += line_h + 8

    out = io.BytesIO()
    img.save(out, format="PNG")
    out.seek(0)
    return out.getvalue()

@st.cache_data(show_spinner=False)
def create_zip_bytes(cards):
    b = io.BytesIO()
    with zipfile.ZipFile(b, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for i, c in enumerate(cards):
            png = generate_png_bytes(c["q"], c["a"])
            zf.writestr(f"flashcard_{i+1}.png", png)
    b.seek(0)
    return b.getvalue()

# ---------------- App Title ----------------
st.image("assets/logo.png", width=120)

st.title("📚 GenAI Study Bot")

# ---------------- Sidebar controls ----------------
with st.sidebar:
    st.header("Settings")
    theme_choice = st.radio("Theme", ["dark", "light"], index=0 if st.session_state.theme=="dark" else 1)
    if theme_choice != st.session_state.theme:
        st.session_state.theme = theme_choice
        inject_css(theme_choice)
        st.rerun()  # apply immediately

    st.markdown("---")
    st.markdown("Flashcards: Quiz mode (one card at a time).")
    st.markdown("Export: PNG (zip) available on demand.")

# ---------------- Tabs layout ----------------
tabs = st.tabs(["Planner","PDF Summarizer","Flashcards (Quiz)","Gemini Chat","Pomodoro","Analytics"])

# ---------------- Planner Tab ----------------
with tabs[0]:
    st.subheader("🗓 Planner")
    subj = st.text_input("Subjects (comma separated)", "Computer Networks, Theory of Computation, Compiler Design")
    hours = st.number_input("Hours/day", 1, 16, 4)
    weak = st.text_input("Weak topics", "Automata")
    if st.button("Generate 7-day plan"):
        with st.spinner("Generating plan..."):
            plan = gemini_client.generate_text(prompts.planner_prompt(subj, hours, weak))
        st.markdown(f"<div class='card'>{plan.replace(chr(10), '<br>')}</div>", unsafe_allow_html=True)

# ---------------- PDF Summarizer Tab ----------------
with tabs[1]:
    st.subheader("📄 PDF Summarizer + Flashcards")
    uploaded = st.file_uploader("Upload PDF (for summary or flashcards)", type=["pdf"])
    if uploaded:
        # save temporary
        with open("temp.pdf", "wb") as f:
            f.write(uploaded.read())
        # extract (fast)
        extracted_text = pdf_reader.extract_text_from_pdf("temp.pdf", max_pages=10)
        st.success("PDF loaded (first pages).")

        if st.button("Summarize PDF"):
            with st.spinner("Summarizing via Gemini..."):
                summary = gemini_client.generate_text(prompts.summarize_prompt(extracted_text))
            st.markdown(f"<div class='card'>{summary.replace(chr(10),'<br>')}</div>", unsafe_allow_html=True)

        if st.button("Generate Flashcards from PDF"):
            with st.spinner("Generating flashcards..."):
                chunks = [extracted_text[i:i+1500] for i in range(0, len(extracted_text), 1500)]
                saved = 0
                for ch in chunks:
                    response = gemini_client.generate_text(
                        f"Convert this into JSON array of flashcards like: [{{'q':'...','a':'...'}},...] Text:\n{ch}"
                    )
                    try:
                        cards = json.loads(response)
                    except Exception:
                        # naive fallback
                        cards = []
                        lines = [l.strip() for l in response.split("\n") if l.strip()]
                        curq = None
                        for ln in lines:
                            if ln.lower().startswith("q") or ln.endswith("?"):
                                curq = ln
                            elif ln.lower().startswith("a") and curq:
                                cards.append({"q": curq, "a": ln})
                                curq = None
                    for c in cards:
                        q_text = c.get("q","").strip()
                        a_text = c.get("a","").strip()
                        if q_text and a_text:
                            emb = gemini_client.get_embedding(q_text + " " + a_text)
                            save_flashcard(q_text, a_text, emb)
                            saved += 1
                st.success(f"Saved {saved} flashcards.")
                st.session_state.flashcards_list = None  # reload later

# ---------------- Flashcards (Quiz Mode) Tab ----------------
with tabs[2]:
    st.subheader("🧠 Flashcards — Quiz Mode (single card)")

    # Manual create UI (always visible and fast)
    st.markdown("### Create Flashcard (manual)")
    new_q = st.text_input("Question (manual)")
    new_a = st.text_area("Answer (manual)")
    if st.button("Save Flashcard (manual)"):
        if new_q.strip() and new_a.strip():
            emb = gemini_client.get_embedding(new_q + " " + new_a)
            save_flashcard(new_q.strip(), new_a.strip(), emb)
            st.success("Saved flashcard.")
            st.session_state.flashcards_list = None
        else:
            st.warning("Enter both question and answer.")

    st.markdown("---")

    # Load flashcards lazily
    if st.session_state.flashcards_list is None:
        rows = get_all_flashcards()
        st.session_state.flashcards_list = [{"q": r.question, "a": r.answer} for r in rows]

    cards = st.session_state.flashcards_list

    if not cards:
        st.info("No flashcards found — add manually or generate from PDF.")
    else:
        # ensure index valid
        if st.session_state.current_card_idx >= len(cards):
            st.session_state.current_card_idx = 0

        card = cards[st.session_state.current_card_idx]
        q_html = card["q"].replace("\n", "<br>")
        a_html = card["a"].replace("\n", "<br>")

        # Flashcard flip UI (client-side)
        st.markdown(
            f"""
            <div class="flashcard-container">
              <div class="flashcard" onclick="this.classList.toggle('flip')">
                <div class="flashcard-side flashcard-front card">
                  <h3 style="margin:0">❓ Question</h3>
                  <div style="margin-top:8px">{q_html}</div>
                </div>
                <div class="flashcard-side flashcard-back card">
                  <h3 style="margin:0">💡 Answer</h3>
                  <div style="margin-top:8px">{a_html}</div>
                </div>
              </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        # Controls: next / known / unknown / shuffle
        c1, c2, c3, c4 = st.columns(4)
        if c1.button("Next random"):
            st.session_state.current_card_idx = random.randrange(len(cards))
            st.rerun()

        if c2.button("I knew it"):
            idx = st.session_state.current_card_idx
            st.session_state.flash_progress[idx] = st.session_state.flash_progress.get(idx, {"correct":0,"wrong":0})
            st.session_state.flash_progress[idx]["correct"] += 1
            st.success("Marked as known")

        if c3.button("I didn't know"):
            idx = st.session_state.current_card_idx
            st.session_state.flash_progress[idx] = st.session_state.flash_progress.get(idx, {"correct":0,"wrong":0})
            st.session_state.flash_progress[idx]["wrong"] += 1
            st.info("Marked as unknown")

        if c4.button("Shuffle deck"):
            random.shuffle(st.session_state.flashcards_list)
            st.session_state.current_card_idx = 0
            st.rerun()

        # Export actions (lazy, cached PNGs)
        st.markdown("### Export")
        if st.button("Download current as PNG"):
            png_bytes = generate_png_bytes(card["q"], card["a"])
            st.download_button("Download PNG", data=png_bytes, file_name="flashcard.png", mime="image/png")

        if st.button("Download ALL as ZIP"):
            # create ZIP lazily; cached by create_zip_bytes
            zip_bytes = create_zip_bytes(cards)
            st.download_button("Download ZIP", data=zip_bytes, file_name="flashcards_pngs.zip", mime="application/zip")

        # Show quick progress summary
        total_tracked = sum(v.get("correct", 0) + v.get("wrong", 0) for v in st.session_state.flash_progress.values())
        st.markdown(f"<div class='small-muted'>Cards tracked: {len(st.session_state.flash_progress)}  •  Total answers recorded: {total_tracked}</div>", unsafe_allow_html=True)

# ---------------- Gemini Chat Tab ----------------
with tabs[3]:
    st.subheader("💬 Chat with Gemini")
    user_msg = st.text_area("Your message to Gemini", height=140)
    a_col, b_col = st.columns([1,1])
    if a_col.button("Send"):
        if user_msg.strip():
            st.session_state.chat_history.append(("You", user_msg))
            with st.spinner("Gemini thinking..."):
                reply = gemini_client.generate_text(user_msg)
            st.session_state.chat_history.append(("Gemini", reply))
            st.rerun()
        else:
            st.warning("Type something first.")

    if b_col.button("Clear chat"):
        st.session_state.chat_history = []
        st.success("Chat cleared")

    # display recent history
    for who, text in st.session_state.chat_history[-8:]:
        st.markdown(f"<div class='card'><b>{who}:</b> {text}</div>", unsafe_allow_html=True)

# ---------------- Pomodoro Tab ----------------
with tabs[4]:
    st.subheader("⏱ Pomodoro")
    p_mins = st.number_input("Study minutes", min_value=1, max_value=120, value=25)
    if st.button("Start Pomodoro"):
        placeholder = st.empty()
        total = p_mins * 60
        st.success("Timer started — focus!")
        while total:
            m = total // 60
            s = total % 60
            placeholder.markdown(f"<h2 style='text-align:center;color:#ff6b6b'>{m:02d}:{s:02d}</h2>", unsafe_allow_html=True)
            time.sleep(1)
            total -= 1
        placeholder.markdown("<h2 style='text-align:center;color:#00c853'>✔ Time's up!</h2>", unsafe_allow_html=True)
        save_pomodoro(p_mins, datetime.datetime.now().isoformat())
        st.balloons()

# ---------------- Analytics Tab ----------------
with tabs[5]:
    st.subheader("📊 Analytics")
    rows = get_pomodoro_stats()
    if rows:
        df = pd.DataFrame([{"Minutes": r.duration_min, "Time": r.timestamp} for r in rows])
        st.dataframe(df)
        st.write("Total sessions:", len(df))
        st.write("Total minutes:", df["Minutes"].sum())
    else:
        st.info("No pomodoro data yet.")
