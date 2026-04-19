import streamlit as st
import os
from pipeline import run_pipeline
from chatbot import chat, reset_chat

st.set_page_config(
    page_title="Drishti AI · Monument Recognition",
    page_icon="🏛️",
    layout="wide",
)

st.markdown("""
<style>
  @import url('https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@400;600;700&family=DM+Sans:wght@300;400;500&display=swap');
  :root{--gold:#C9A84C;--gold-light:#E8C97A;--dark:#0D0B08;--surface:#1A1712;--surface2:#231F19;--text:#F0EAE0;--muted:#8A8070;}
  html,body,[class*="css"]{font-family:'DM Sans',sans-serif;background:var(--dark);color:var(--text);}
  h1,h2,h3,h4{font-family:'Cormorant Garamond',serif;}
  .main-title{font-family:'Cormorant Garamond',serif;font-size:3rem;font-weight:700;background:linear-gradient(135deg,var(--gold-light),var(--gold));-webkit-background-clip:text;-webkit-text-fill-color:transparent;}
  .subtitle{font-size:.95rem;color:var(--muted);letter-spacing:.15em;text-transform:uppercase;margin-bottom:2rem;}
  .monument-card{background:var(--surface);border:1px solid rgba(201,168,76,.25);border-radius:12px;padding:1.8rem 2rem;margin-top:1rem;}
  .monument-name{font-family:'Cormorant Garamond',serif;font-size:2.2rem;font-weight:700;color:var(--gold-light);}
  .monument-info{color:#C8BFA8;font-size:.95rem;line-height:1.7;margin-top:.8rem;}
  .reason-box{background:var(--surface2);border-left:3px solid var(--gold);border-radius:4px 8px 8px 4px;padding:.9rem 1.2rem;font-size:.9rem;color:#C8BFA8;margin-top:1rem;}
  .candidate-row{display:flex;justify-content:space-between;padding:.5rem 0;border-bottom:1px solid rgba(255,255,255,.05);font-size:.85rem;}

  /* Chat bubbles */
  .chat-user{background:rgba(201,168,76,0.12);border:1px solid rgba(201,168,76,0.2);border-radius:12px 12px 4px 12px;padding:.75rem 1rem;margin:.4rem 0 .4rem 2rem;font-size:.9rem;color:var(--text);}
  .chat-bot{background:var(--surface2);border:1px solid rgba(255,255,255,0.06);border-radius:12px 12px 12px 4px;padding:.75rem 1rem;margin:.4rem 2rem .4rem 0;font-size:.9rem;color:#C8BFA8;line-height:1.6;}
  .chat-label-user{text-align:right;font-size:.7rem;color:var(--gold);letter-spacing:.08em;text-transform:uppercase;margin-bottom:.1rem;margin-right:.3rem;}
  .chat-label-bot{font-size:.7rem;color:var(--muted);letter-spacing:.08em;text-transform:uppercase;margin-bottom:.1rem;margin-left:.3rem;}
  .chat-container{max-height:420px;overflow-y:auto;padding:.5rem 0;}

  .stButton>button{background:linear-gradient(135deg,#B8922A,var(--gold));color:#0D0B08;font-weight:600;border:none;border-radius:8px;padding:.6rem 2rem;width:100%;}
  .stTextInput input{background:var(--surface2)!important;color:var(--text)!important;border-color:rgba(201,168,76,.25)!important;}
  div[data-testid="stFileUploader"]{background:var(--surface);border:1.5px dashed rgba(201,168,76,.35);border-radius:10px;}
</style>
""", unsafe_allow_html=True)

# ── SESSION STATE ──────────────────────────────────────────────────────────────
if "result"         not in st.session_state: st.session_state.result = None
if "chat_history"   not in st.session_state: st.session_state.chat_history = []
if "chat_messages"  not in st.session_state: st.session_state.chat_messages = []  # for display

# ── HEADER ─────────────────────────────────────────────────────────────────────
st.markdown('<div class="main-title">🏛 Drishti AI</div>', unsafe_allow_html=True)
st.markdown('<div class="subtitle">Monument Recognition + Heritage Guide · Powered by LLaVA & Mistral</div>', unsafe_allow_html=True)
st.divider()

# ── LAYOUT ─────────────────────────────────────────────────────────────────────
left_col, right_col = st.columns([1, 1.5], gap="large")

# ── LEFT: INPUT ────────────────────────────────────────────────────────────────
with left_col:
    st.markdown("#### 📸 Upload Monument Image")
    image_file = st.file_uploader("", type=["png","jpg","jpeg"], label_visibility="collapsed")
    if image_file:
        st.image(image_file, use_column_width=True)

    st.markdown("#### 📍 Your Location")
    place = st.text_input("Place name", value="Konark", placeholder="e.g. Konark, Puri, Bhubaneswar...")
    st.caption("💡 Any city or town name — powered by OpenStreetMap")
    st.markdown("<br>", unsafe_allow_html=True)

    detect_btn = st.button("🔍 Identify Monument", use_container_width=True)

    if st.session_state.result and not detect_btn:
        if st.button("🔄 New Scan", use_container_width=True):
            st.session_state.result = None
            st.session_state.chat_history = []
            st.session_state.chat_messages = []
            st.rerun()

# ── RIGHT: RESULTS + CHAT ──────────────────────────────────────────────────────
with right_col:

    # ── DETECTION ─────────────────────────────────────────────────────────────
    if detect_btn:
        if not image_file:
            st.error("Please upload a monument image first.")
        else:
            temp_path = "temp_upload.jpg"
            with open(temp_path, "wb") as f:
                f.write(image_file.read())
            with st.spinner(f"🔭 Resolving '{place}' and analysing image..."):
                try:
                    result = run_pipeline(temp_path, place)
                finally:
                    if os.path.exists(temp_path):
                        os.remove(temp_path)

            if "error" in result:
                st.error(result["error"])
            else:
                st.session_state.result = result
                st.session_state.chat_history = []
                st.session_state.chat_messages = []

    # ── RESULT CARD ───────────────────────────────────────────────────────────
    result = st.session_state.result
    if result:
        st.caption(f"📍 **{result['resolved_location']}** ({result['resolved_lat']:.4f}, {result['resolved_lon']:.4f})")
        if result.get("safety_net"):
            st.warning("⚠ Auto-corrected via safety net.")

        confidence = result["confidence"]
        conf_color = "#5DBF6E" if confidence >= 75 else "#E6B450" if confidence >= 50 else "#D9534F"

        st.markdown(f"""
        <div class="monument-card">
          <div class="monument-name">{result['name']}</div>
          <div class="monument-info">{result['info']}</div>
          <div class="reason-box"><strong style="color:#C9A84C">Why this match?</strong><br>{result['reason']}</div>
          <div style="margin-top:.5rem;font-size:.78rem;color:#7A7060;font-style:italic">{result.get('ruling_out','')}</div>
        </div>""", unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)
        st.progress(confidence / 100)
        st.markdown(f'<span style="color:{conf_color};font-weight:600">{confidence}% confidence</span>', unsafe_allow_html=True)

        with st.expander("📊 Top Candidates & Vision Analysis"):
            for c in result["top_candidates"]:
                is_match = c["name"] == result["name"]
                col_a, col_b = st.columns([3,1])
                col_a.markdown(f"{'✓ ' if is_match else ''} **{c['name']}**" if is_match else c["name"])
                col_b.markdown(f"`{c['score']:.3f}` · {c['dist']}km")
            st.divider()
            st.caption("LLaVA Vision Analysis")
            st.text(result["vision_description"])

        # ── CHATBOT ───────────────────────────────────────────────────────────
        st.markdown("---")
        st.markdown(f"### 💬 Ask Drishti about *{result['name']}*")
        st.caption("Ask about history, architecture, visiting tips, nearby places, festivals...")

        # Render chat history
        if st.session_state.chat_messages:
            chat_html = '<div class="chat-container">'
            for msg in st.session_state.chat_messages:
                if msg["role"] == "user":
                    chat_html += f'<div class="chat-label-user">You</div><div class="chat-user">{msg["content"]}</div>'
                else:
                    chat_html += f'<div class="chat-label-bot">Drishti</div><div class="chat-bot">{msg["content"]}</div>'
            chat_html += '</div>'
            st.markdown(chat_html, unsafe_allow_html=True)

        # Input row
        input_col, btn_col = st.columns([5, 1])
        with input_col:
            user_msg = st.text_input(
                "chat_input", label_visibility="collapsed",
                placeholder=f"Ask anything about {result['name']}...",
                key="chat_input_box"
            )
        with btn_col:
            send_btn = st.button("Send", key="send_btn")

        col1, col2 = st.columns(2)
        with col1:
            if st.button("🗑 Clear Chat", use_container_width=True):
                st.session_state.chat_history = []
                st.session_state.chat_messages = []
                st.rerun()
        with col2:
            # Quick question suggestions
            suggestions = [
                f"When was {result['name']} built?",
                "What is the architectural style?",
                "What are the best visiting tips?",
                "Tell me about nearby attractions.",
            ]
            quick = st.selectbox("Quick questions", [""] + suggestions, label_visibility="collapsed")
            if quick:
                user_msg = quick

        # Process message
        if (send_btn or quick) and user_msg:
            with st.spinner("Drishti is thinking..."):
                reply, st.session_state.chat_history = chat(
                    st.session_state.chat_history, user_msg, result
                )
            st.session_state.chat_messages.append({"role": "user",      "content": user_msg})
            st.session_state.chat_messages.append({"role": "assistant", "content": reply})
            st.rerun()

    else:
        st.markdown("""
        <div style="height:300px;display:flex;flex-direction:column;align-items:center;
                    justify-content:center;opacity:.35;text-align:center;gap:.7rem">
          <div style="font-size:3rem">🏯</div>
          <div style="font-family:'Cormorant Garamond',serif;font-size:1.4rem">
            Upload an image & enter your location
          </div>
          <div style="font-size:.8rem;letter-spacing:.1em;text-transform:uppercase">
            Then chat with Drishti about the monument
          </div>
        </div>""", unsafe_allow_html=True)