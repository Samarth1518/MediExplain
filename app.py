import streamlit as st
import pdfplumber
import easyocr
import ollama
import chromadb
from PIL import Image
import numpy as np
import uuid
import json
import re
import io

# --- PAGE CONFIG ---
st.set_page_config(page_title="MediExplain AI", page_icon="🩺", layout="wide")

# --- CSS ---
def apply_css():
    st.markdown("""
        <style>
        @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;700&family=Playfair+Display:wght@700;900&display=swap');
        :root { --mint: #0d9488; --cream: #fdfaf6; --slate: #1e293b; --danger: #dc2626; --ok: #16a34a; }
        .stApp { background-color: var(--cream); font-family: 'DM Sans', sans-serif; }
        .top-banner { background: linear-gradient(135deg, #0d9488, #0f766e, #134e4a); padding: 2rem; border-radius: 0 0 2rem 2rem; color: white; text-align: center; margin-bottom: 2rem; }
        .top-banner h1 { color: white; margin: 0; font-size: 2.5rem; font-weight: 900; }
        .card { background: white; padding: 1.5rem; border-radius: 1rem; box-shadow: 0 4px 6px rgba(0,0,0,0.05); margin-bottom: 1rem; border: 1px solid rgba(0,0,0,0.05); }
        .badge { padding: 0.3rem 0.8rem; border-radius: 999px; font-size: 0.7rem; font-weight: 700; color: white; display: inline-block; text-transform: uppercase; }
        .badge-high { background-color: var(--danger); }
        .badge-low { background-color: #3b82f6; }
        .badge-normal { background-color: var(--ok); }
        .bubble { padding: 0.8rem 1.2rem; border-radius: 1rem; max-width: 80%; margin-bottom: 0.8rem; }
        .user { align-self: flex-end; background: var(--mint); color: white; margin-left: auto; }
        .ai { align-self: flex-start; background: #f1f5f9; color: var(--slate); }
        .highlight-row { display: flex; justify-content: space-between; align-items: center; padding: 1rem; border-radius: 0.75rem; margin-bottom: 0.75rem; background: white; border-left: 5px solid var(--ok); border: 1px solid rgba(0,0,0,0.05); }
        .highlight-row.abnormal { border-left-color: var(--danger); background: #fff1f2; }
        .stButton>button { border-radius: 0.75rem !important; font-weight: 700 !important; }
        </style>
    """, unsafe_allow_html=True)

# --- STATE ---
def init_state():
    if "data" not in st.session_state:
        st.session_state.data = {"text": "", "explanation": "", "highlights": [], "chat": [], "loaded": False}
    if "session_id" not in st.session_state:
        st.session_state.session_id = str(uuid.uuid4())
    st.session_state.model = "llama3.2"

# --- CORE ---
@st.cache_resource
def get_ocr(): return easyocr.Reader(["en"], gpu=False, verbose=False)

def extract_text(file):
    if file.type == "application/pdf":
        with pdfplumber.open(file) as pdf: return "\n".join([p.extract_text() or "" for p in pdf.pages])
    img = Image.open(io.BytesIO(file.read()))
    return "\n".join(get_ocr().readtext(np.array(img), detail=0, paragraph=True))

def single_pass_analyze(text):
    """The absolute fastest way: One model call for everything."""
    prompt = f"""
    Act as a medical expert. Analyze the report and return a JSON object with:
    1. "explanation": A DETAILED, LONG, and PROFESSIONAL summary for the patient (at least 3-4 paragraphs).
    2. "values": A list of objects {{"n": "Name", "v": "Value", "r": "Range", "s": "HIGH/LOW/NORMAL"}}.
    
    REPORT:
    {text[:2500]}
    """
    try:
        # Using format="json" and low temperature for speed and precision
        res = ollama.chat(
            model=st.session_state.model, 
            messages=[{"role": "user", "content": prompt}], 
            format="json",
            options={"temperature": 0.1, "num_predict": 1500}
        )
        return json.loads(res['message']['content'])
    except:
        return {"explanation": "Analysis timed out. Please try a smaller file.", "values": []}

# --- UI ---
def main():
    apply_css()
    init_state()
    st.markdown('<div class="top-banner"><h1>🩺 MediExplain AI</h1><p>Instant One-Pass Analysis</p></div>', unsafe_allow_html=True)
    
    if not st.session_state.data["loaded"]:
        st.markdown('<div class="card" style="text-align:center;"><h2>Upload Report</h2><p>This version uses "One-Pass" technology to give you results as fast as possible.</p></div>', unsafe_allow_html=True)
        uploaded = st.file_uploader("Upload PDF or Image", type=["pdf", "png", "jpg", "jpeg"])
        if uploaded:
            with st.status("⚡ Analyzing...", expanded=True) as status:
                st.write("📖 Reading...")
                raw = extract_text(uploaded)
                if raw:
                    st.session_state.data["text"] = raw
                    st.write("🧠 AI is analyzing everything in one go...")
                    result = single_pass_analyze(raw)
                    st.session_state.data["explanation"] = result.get("explanation", "")
                    st.session_state.data["highlights"] = result.get("values", [])
                    st.session_state.data["loaded"] = True
                    status.update(label="✅ Ready!", state="complete")
                    st.rerun()
    else:
        t1, t2, t3 = st.tabs(["📋 Detailed Summary", "🔬 Lab Results", "💬 Chat"])
        with t1:
            st.markdown(f'<div class="card">{st.session_state.data["explanation"]}</div>', unsafe_allow_html=True)
        with t2:
            st.markdown('<span class="section-label">Detected Values</span>', unsafe_allow_html=True)
            for v in st.session_state.data["highlights"]:
                s = str(v.get("s", "NORMAL")).upper()
                cls = "abnormal" if s in ["HIGH", "LOW"] else ""
                b_cls = "badge-high" if s=="HIGH" else ("badge-low" if s=="LOW" else "badge-normal")
                st.markdown(f'<div class="highlight-row {cls}"><div><b>{v.get("n")}</b><br><small>{v.get("v")} ({v.get("r")})</small></div><div class="badge {b_cls}">{s}</div></div>', unsafe_allow_html=True)
        with t3:
            for m in st.session_state.data["chat"]:
                role = "user" if m["role"]=="user" else "ai"
                st.markdown(f'<div class="bubble {role}">{m["content"]}</div>', unsafe_allow_html=True)
            with st.form("chat", clear_on_submit=True):
                q = st.text_input("Ask a question...")
                if st.form_submit_button("Send➤") and q:
                    st.session_state.data["chat"].append({"role": "user", "content": q})
                    # Use the same model for instant response
                    ans = ollama.chat(model=st.session_state.model, messages=[{"role":"user","content":f"Report: {st.session_state.data['text'][:2000]}\nQuestion: {q}"}])
                    st.session_state.data["chat"].append({"role": "assistant", "content": ans['message']['content']})
                    st.rerun()
        if st.button("🔄 New Analysis"):
            st.session_state.data = {"text": "", "explanation": "", "highlights": [], "chat": [], "loaded": False}
            st.rerun()

if __name__ == "__main__": main()
