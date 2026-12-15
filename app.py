# Interview Coach - مدرب المقابلات
# An AI agent that runs mock job interviews: it asks questions, listens to your
# spoken answers, and gives hiring-manager feedback on each one, then a final
# report. Works locally or as a public app on Streamlit Community Cloud.
#
# Run locally:  python -m streamlit run app.py
 
import html as _html
import json
import os
import re
import uuid
from datetime import datetime
from pathlib import Path
 
import pandas as pd
import streamlit as st
from google import genai
from google.genai import types
 
HISTORY_FILE = Path(__file__).parent / "history.json"
DEFAULT_MODEL = "gemini-3.6-flash"
PUBLIC_MAX_INTERVIEWS = 3  # per visitor session, protects the shared free quota
 
# ------------------------------------------------------------------ copy ---
TEXT = {
    "ar": {
        "dir": "rtl",
        "lang_name": "Arabic (clear, friendly Saudi tone)",
        "brand": "ورقة تقييم مقابلة",
        "q_mark": "س:",
        "a_mark": "ج:",
        "hero_q": "عرّفينا بنفسك، وليش هالوظيفة بالذات؟",
        "hero_lead": "تدرّبي على مقابلتك بصوتك. تسمعين السؤال، تجاوبين، وتاخذين تقييم مدير توظيف على كل إجابة.",
        "asks": "المقابِل يسأل",
        "setup": "جهّزي المقابلة",
        "role": "الوظيفة",
        "role_default": "Data Analyst",
        "company": "الشركة",
        "company_ph": "اختياري",
        "level": "مستواك",
        "levels": ["حديثة تخرج", "خبرة سنة إلى 3", "خبرة متوسطة"],
        "type": "نوع المقابلة",
        "types": ["شخصية وسلوكية", "تقنية", "مختلطة"],
        "count": "عدد الأسئلة",
        "more": "خصّصيها على سيرتك",
        "cv": "الصقي ملخص سيرتك، والأسئلة بتكون عن مشاريعك",
        "advanced": "إعدادات متقدمة",
        "api_key": "مفتاح Gemini API",
        "api_help": "مجاني من aistudio.google.com",
        "model": "النموذج",
        "start": "ابدئي المقابلة",
        "no_key": "أضيفي مفتاح Gemini API في الإعدادات المتقدمة، وبعدها تقدرين تبدئين.",
        "limit": "وصلتي حد التجربة لهالجلسة ({n} مقابلات). حدّثي الصفحة بعد شوي وجربي مرة ثانية.",
        "privacy": "صوتك ينرسل لـ Gemini عشان يقيّمه بس، وما نحفظه عندنا.",
        "question": "س{i} من {n}",
        "look_for": "وش يدور عليه المقابِل",
        "record": "سجّلي إجابتك",
        "evaluate": "قيّمي إجابتي",
        "skip": "تخطي السؤال",
        "next": "السؤال اللي بعده",
        "finish": "أنهي المقابلة",
        "thinking": "يجهز الأسئلة...",
        "listening": "يسمع إجابتك ويقيّمها...",
        "writing": "يكتب تقريرك...",
        "score": "الدرجة",
        "of10": "من 10",
        "transcript": "اللي قلتيه",
        "fill_note": "المحوّط بالأحمر كلمات حشو",
        "strengths": "اللي ضبط",
        "improve": "اللي تحسنينه",
        "star": "هيكل STAR",
        "star_names": {"situation": "الموقف", "task": "المهمة", "action": "التصرف", "result": "النتيجة"},
        "delivery": "الإلقاء والثقة",
        "better": "شوفي إجابة أقوى",
        "report": "تقرير المقابلة",
        "tips": "ركزي على هذي في المقابلة الجاية",
        "answers": "إجاباتك",
        "skipped": "متخطى",
        "restart": "مقابلة جديدة",
        "lang_changed": "هالمقابلة بدأت بلغة ثانية، فالتقييم بيكمل بلغتها. ابدئي مقابلة جديدة عشان تكون كلها بهاللغة.",
        "how": ["اكتبي الوظيفة ونوع المقابلة", "جاوبي على كل سؤال بصوتك", "خذي تقييم كل إجابة وتقرير بالنهاية"],
        "before_title": "قبل ما تجاوبين",
        "before_tips": ["خذي نفس، وفكري بمثال حقيقي من خبرتك", "رتبي كلامك: الموقف، المهمة، تصرفك، والنتيجة", "حطي رقم أو نتيجة واضحة إذا تقدرين", "دقيقة إلى دقيقتين تكفي"],
        "tab_mock": "المقابلة",
        "tab_history": "تقدمي",
        "no_history": "ما فيه مقابلات للحين. خلصي أول مقابلة وبتشوفين تقدمك هنا.",
        "session_note": "السجل هنا لهالجلسة بس، ويروح إذا سكرتي الصفحة.",
        "done": "مقابلات",
        "best": "أعلى درجة",
        "avg": "المتوسط",
        "trend": "درجاتك",
        "delete_all": "امسحي السجل",
        "error": "ما قدر يكمل الطلب: {e}. تأكدي من المفتاح واسم النموذج، وجربي مرة ثانية.",
    },
    "en": {
        "dir": "ltr",
        "lang_name": "English",
        "brand": "Interview evaluation sheet",
        "q_mark": "Q:",
        "a_mark": "A:",
        "hero_q": "Tell us about yourself, and why this role?",
        "hero_lead": "Practice your interview out loud. Hear the question, answer it, and get a hiring manager's feedback on every answer.",
        "asks": "The interviewer asks",
        "setup": "Set up your interview",
        "role": "Role",
        "role_default": "Data Analyst",
        "company": "Company",
        "company_ph": "Optional",
        "level": "Your level",
        "levels": ["Fresh graduate", "1-3 years", "Mid-level"],
        "type": "Interview type",
        "types": ["Behavioral / HR", "Technical", "Mixed"],
        "count": "Questions",
        "more": "Tailor it to your CV",
        "cv": "Paste a summary of your CV and the questions will be about your projects",
        "advanced": "Advanced settings",
        "api_key": "Gemini API key",
        "api_help": "Free at aistudio.google.com",
        "model": "Model",
        "start": "Start the interview",
        "no_key": "Add a Gemini API key in Advanced settings to start.",
        "limit": "You've reached the trial limit for this session ({n} interviews). Refresh the page later to try again.",
        "privacy": "Your voice is sent to Gemini only to evaluate it. We don't store it.",
        "question": "Q{i} of {n}",
        "look_for": "What the interviewer looks for",
        "record": "Record your answer",
        "evaluate": "Evaluate my answer",
        "skip": "Skip question",
        "next": "Next question",
        "finish": "Finish the interview",
        "thinking": "Preparing your questions...",
        "listening": "Listening and evaluating...",
        "writing": "Writing your report...",
        "score": "Score",
        "of10": "out of 10",
        "transcript": "What you said",
        "fill_note": "Circled words are fillers",
        "strengths": "What worked",
        "improve": "What to improve",
        "star": "STAR structure",
        "star_names": {"situation": "Situation", "task": "Task", "action": "Action", "result": "Result"},
        "delivery": "Delivery and confidence",
        "better": "See a stronger answer",
        "report": "Interview report",
        "tips": "Focus on these next time",
        "answers": "Your answers",
        "skipped": "Skipped",
        "restart": "New interview",
        "lang_changed": "This interview started in another language, so feedback continues in that language. Start a new interview to switch.",
        "how": ["Enter the role and interview type", "Answer each question out loud", "Get feedback on every answer and a final report"],
        "before_title": "Before you answer",
        "before_tips": ["Take a breath and think of a real example", "Structure it: situation, task, action, result", "Add a number or a clear outcome if you can", "One to two minutes is enough"],
        "tab_mock": "Interview",
        "tab_history": "Progress",
        "no_history": "No interviews yet. Finish your first one and your progress shows up here.",
        "session_note": "History here lasts for this session only and clears when you close the page.",
        "done": "Interviews",
        "best": "Best score",
        "avg": "Average",
        "trend": "Your scores",
        "delete_all": "Clear history",
        "error": "The request didn't go through: {e}. Check the key and model name, then try again.",
    },
}
 
# --------------------------------------------------------------- schemas ---
QUESTIONS_SCHEMA = {
    "type": "object",
    "properties": {"questions": {"type": "array", "items": {
        "type": "object",
        "properties": {
            "question": {"type": "string"},
            "category": {"type": "string"},
            "what_they_look_for": {"type": "string"},
        },
        "required": ["question", "category", "what_they_look_for"],
    }}},
    "required": ["questions"],
}
 
FEEDBACK_SCHEMA = {
    "type": "object",
    "properties": {
        "transcript": {"type": "string"},
        "score": {"type": "integer"},
        "strengths": {"type": "array", "items": {"type": "string"}},
        "improvements": {"type": "array", "items": {"type": "string"}},
        "star": {"type": "object", "properties": {
            "situation": {"type": "boolean"}, "task": {"type": "boolean"},
            "action": {"type": "boolean"}, "result": {"type": "boolean"},
            "note": {"type": "string"},
        }, "required": ["situation", "task", "action", "result", "note"]},
        "filler_words": {"type": "array", "items": {"type": "string"}},
        "delivery": {"type": "string"},
        "better_answer": {"type": "string"},
    },
    "required": ["transcript", "score", "strengths", "improvements",
                 "star", "filler_words", "delivery", "better_answer"],
}
 
REPORT_SCHEMA = {
    "type": "object",
    "properties": {
        "overall_score": {"type": "integer"},
        "verdict": {"type": "string"},
        "summary": {"type": "string"},
        "top_tips": {"type": "array", "items": {"type": "string"}},
    },
    "required": ["overall_score", "verdict", "summary", "top_tips"],
}
 
 
# ------------------------------------------------------------ AI helpers ---
def ask_gemini(client, model, contents, schema, system):
    """Call Gemini and return parsed JSON that follows `schema`."""
    response = client.models.generate_content(
        model=model,
        contents=contents,
        config=types.GenerateContentConfig(
            system_instruction=system,
            response_mime_type="application/json",
            response_schema=schema,
            temperature=0.6,
        ),
    )
    return json.loads(response.text)
 
 
def coach_system(lang_name, cfg) -> str:
    return (
        "You are an experienced, warm but honest interview coach and hiring "
        f"manager. Write every field of your output in {lang_name} ONLY, "
        "even when the candidate speaks another language. The single "
        "exception is a transcript, which stays in the language actually "
        f"spoken.\nThe candidate is interviewing for: {cfg['role']}"
        + (f" at {cfg['company']}" if cfg["company"] else "")
        + f". Level: {cfg['level']}. Interview type: {cfg['type']}."
        + (f"\nCandidate CV summary:\n{cfg['cv']}" if cfg["cv"] else "")
    )
 
 
def generate_questions(client, model, lang_name, cfg) -> list:
    prompt = (
        f"Write {cfg['count']} realistic interview questions in {lang_name}, "
        "ordered like a real interview (warm-up first, hardest in the middle, "
        "closing question last). Mix question styles. If a CV is given, ask "
        "about specific projects in it. For each question add a short "
        "category and one sentence on what the interviewer is looking for."
    )
    data = ask_gemini(client, model, [prompt], QUESTIONS_SCHEMA, coach_system(lang_name, cfg))
    return data["questions"][: cfg["count"]]
 
 
def evaluate_answer(client, model, lang_name, cfg, question, audio_bytes, mime) -> dict:
    prompt = (
        f"Interview question: {question['question']}\n"
        f"What the interviewer looks for: {question['what_they_look_for']}\n\n"
        "The attached audio is the candidate's spoken answer. "
        "1) Transcribe it exactly as spoken, in the language spoken, keeping "
        "filler words. 2) Score it from 1 to 10 the way a real hiring manager "
        "would. 3) List concrete strengths and improvements. 4) Check STAR "
        "structure (for non-behavioral questions, judge whether the answer is "
        "structured and explain in the note). 5) List the filler words or "
        "repeated phrases you heard, exactly as they appear in the transcript. "
        "6) Comment on delivery: pace, confidence, clarity. 7) Write a "
        f"stronger version of the answer in {lang_name}, in the candidate's "
        "voice, that stays true to what they said and invents no new "
        "experience."
    )
    contents = [prompt, types.Part.from_bytes(data=audio_bytes, mime_type=mime)]
    return ask_gemini(client, model, contents, FEEDBACK_SCHEMA, coach_system(lang_name, cfg))
 
 
def final_report(client, model, lang_name, cfg, answers) -> dict:
    lines = []
    for i, a in enumerate(answers, 1):
        if a.get("skipped"):
            lines.append(f"Q{i}: {a['question']}\n(skipped)")
        else:
            fb = a["feedback"]
            lines.append(f"Q{i}: {a['question']}\nAnswer: {fb['transcript']}\nScore: {fb['score']}/10")
    prompt = (
        "Here is the whole mock interview:\n\n" + "\n\n".join(lines)
        + "\n\nGive an overall score out of 10, a one-line hiring verdict, a "
        "short summary of how it went, and the 3 most useful tips for the "
        "next interview."
    )
    return ask_gemini(client, model, [prompt], REPORT_SCHEMA, coach_system(lang_name, cfg))
 
 
# ---------------------------------------------------------- app plumbing ---
def secret_key() -> str:
    try:
        return st.secrets.get("GEMINI_API_KEY", "")
    except Exception:  # no secrets file when running locally
        return ""
 
 
PUBLIC_KEY = secret_key()
PUBLIC = bool(PUBLIC_KEY)  # deployed with a shared key: limits + session-only history
 
 
def load_history() -> list:
    if PUBLIC:
        return st.session_state.setdefault("history", [])
    if HISTORY_FILE.exists():
        try:
            return json.loads(HISTORY_FILE.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            return []
    return []
 
 
def add_history(entry: dict) -> None:
    history = load_history()
    history.append(entry)
    if not PUBLIC:
        HISTORY_FILE.write_text(json.dumps(history, ensure_ascii=False, indent=2), encoding="utf-8")
 
 
def clear_history() -> None:
    if PUBLIC:
        st.session_state["history"] = []
    else:
        HISTORY_FILE.unlink(missing_ok=True)
 
 
# ----------------------------------------------------------------- style ---
CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Almarai:wght@300;400;700;800&family=Aref+Ruqaa:wght@400;700&family=Caveat:wght@500;700&display=swap');
:root{
  --pad:#FFF6C4; --rule:#B9D1EC; --margin:#E58A8A; --ink:#1D3A8F; --ink-soft:#3D5299;
  --pen:#C8102E; --lead:#55585E; --sheet:#FFFFFF;
  --hand:'Aref Ruqaa','Caveat',cursive;
}
:where(html, body, .stApp *:not([data-testid="stIconMaterial"]):not([class*="material"])){
  font-family:'Almarai', system-ui, sans-serif !important;
}
.stApp{
  color:var(--ink);
  background-color:var(--pad);
  background-image:repeating-linear-gradient(to bottom, transparent 0 31px, var(--rule) 31px 32px);
  background-attachment:local;
}
.stApp .main, [data-testid="stMain"]{background:transparent;}
#MainMenu, footer, [data-testid="stToolbar"], [data-testid="stDecoration"]{display:none !important;}
header[data-testid="stHeader"]{display:none !important;}
.block-container{max-width:1180px; padding:1.4rem clamp(1rem,3vw,2.5rem) 5rem; border-inline-start:2px solid var(--margin);}
h1,h2,h3,h4,p,li,label{color:var(--ink);}
.pen, .pen *{font-family:var(--hand) !important; color:var(--pen) !important;}
 
.sheet-head{display:flex; justify-content:space-between; align-items:baseline; gap:12px; flex-wrap:wrap;
  border-bottom:2px solid var(--ink); padding-bottom:8px; margin:.4rem 0 1.4rem;}
.sheet-head b{font-weight:800; font-size:1.25rem;}
.sheet-head span{color:var(--lead); font-size:.9rem;}
 
.q{margin:.4rem 0 1.2rem;}
.q .num{font-family:var(--hand) !important; color:var(--pen); font-size:1.5rem; line-height:1.6; padding-top:.3rem;}
.q h1{font-weight:800; font-size:clamp(1.55rem,5vw,2.4rem); line-height:1.45; margin:.3rem 0 .6rem; color:var(--ink);}
.q .cat{display:inline-block; font-family:var(--hand) !important; color:var(--pen); font-size:1.15rem;
  transform:rotate(-2deg); border-bottom:2px solid var(--pen); line-height:1.3;}
.q .note{color:var(--lead); font-size:.95rem; line-height:1.9; margin-top:.5rem;}
.boxes{display:flex; gap:8px; margin:.8rem 0 0; flex-wrap:wrap;}
.boxes span{width:22px; height:22px; border:2px solid var(--ink); border-radius:3px; display:grid; place-items:center;
  font-family:var(--hand) !important; color:var(--pen); font-size:1.2rem; line-height:1; background:var(--sheet);}
.boxes span.now{border-color:var(--pen);}
.tick{position:relative;}
.tick:after{content:""; position:absolute; left:50%; top:42%; width:6px; height:12px; border:solid var(--pen);
  border-width:0 3px 3px 0; transform:translate(-50%,-50%) rotate(40deg);}
 
.lead{font-size:clamp(1rem,2.6vw,1.1rem); line-height:2; color:var(--ink-soft); margin:0 0 1.4rem; max-width:58ch;}
.howto{margin:0 0 1.2rem; padding-inline-start:1.4em;} .howto li{line-height:32px;} .howto li::marker{font-family:var(--hand); color:var(--pen); font-size:1.2rem;}
.sec{font-weight:800; font-size:1.1rem; margin:1.8rem 0 .4rem; border-bottom:2px solid var(--ink); display:inline-block;}
.small{color:var(--lead); font-size:.88rem; line-height:1.8;}
 
/* answer marked up in red pen */
.marked{position:relative; padding-top:.4rem;}
.grade{float:inline-end; margin:0 0 10px 0; margin-inline-start:16px; width:92px; height:92px; border:3px solid var(--pen);
  border-radius:50% 46% 52% 48%; transform:rotate(-8deg); display:grid; place-items:center; text-align:center;}
.grade b{font-family:var(--hand) !important; color:var(--pen); font-size:2.4rem; line-height:.9; font-weight:700;}
.grade small{display:block; color:var(--pen) !important; font-size:.8rem; font-weight:700;}
.ans{font-size:1.02rem; line-height:32px; color:var(--ink);}
.ans .a{font-family:var(--hand) !important; color:var(--pen); font-size:1.3rem; margin-inline-end:6px;}
.ans mark{background:transparent; color:var(--ink); border:2px solid var(--pen); border-radius:50%; padding:0 6px;}
.notes{clear:both; display:grid; grid-template-columns:1fr; gap:10px; margin-top:1.2rem;}
.notes h4{font-family:var(--hand) !important; color:var(--pen); font-size:1.35rem; font-weight:700; margin:0 0 2px;}
.notes ul{list-style:none; margin:0; padding:0;}
.notes li{line-height:32px; padding-inline-start:26px; position:relative; font-size:.97rem;}
.notes li:before{position:absolute; inset-inline-start:0; top:0; font-family:var(--hand) !important; color:var(--pen); font-size:1.25rem;}
.notes .good li:before{content:"\\2713";}
.notes .fix li:before{content:"\\2190";}
[dir="ltr"] .notes .fix li:before{content:"\\2192";}
.star{display:flex; flex-wrap:wrap; gap:6px 18px; margin:1rem 0 .2rem; line-height:32px;}
.star span{display:inline-flex; align-items:center; gap:6px; font-size:.95rem;}
.star i{font-style:normal; width:20px; height:20px; border:2px solid var(--ink); border-radius:3px; display:grid; place-items:center;
  font-family:var(--hand) !important; color:var(--pen); font-size:1.1rem; background:var(--sheet);}
.penline{font-family:var(--hand) !important; color:var(--pen); font-size:1.2rem; line-height:1.7; margin:.3rem 0;}
@media (max-width:640px){ .notes{grid-template-columns:1fr;} .grade{width:78px; height:78px;} .grade b{font-size:2rem;} }
 
/* report */
.stamp{display:inline-block; border:4px double var(--pen); color:var(--pen); padding:10px 18px; border-radius:8px;
  transform:rotate(-4deg); font-weight:800; font-size:clamp(1.15rem,4vw,1.6rem); line-height:1.5; margin:.6rem 0 1rem;
  max-width:100%; background:rgba(255,255,255,.35);}
.report p{line-height:2; font-size:1.02rem; color:var(--ink);}
.tips{margin:0; padding-inline-start:1.4em;}
.tips li{line-height:32px; font-size:1rem;}
.tips li::marker{font-family:var(--hand); color:var(--pen); font-size:1.2rem;}
 
.stats{display:grid; grid-template-columns:repeat(3,1fr); gap:12px; margin:.6rem 0 1rem;}
.stats div{border:2px solid var(--ink); border-radius:4px; padding:10px 12px; background:var(--sheet);}
.stats b{display:block; font-size:1.6rem; font-weight:800;}
.stats span{color:var(--lead); font-size:.85rem;}
 
/* widgets */
.stButton > button, .stFormSubmitButton > button{border-radius:6px; min-height:3rem; font-weight:700;
  border:2px solid var(--ink); background:var(--sheet); color:var(--ink);}
.stButton > button[kind="primary"], .stFormSubmitButton > button[kind="primaryFormSubmit"], [data-testid="stBaseButton-primary"], [data-testid="stBaseButton-primaryFormSubmit"]{background:var(--ink) !important; color:#fff !important; border-color:var(--ink) !important;}
[data-testid="stBaseButton-primary"] *, [data-testid="stBaseButton-primaryFormSubmit"] *{color:#fff !important;}
.stButton > button[kind="primary"]:hover, .stFormSubmitButton > button[kind="primary"]:hover{background:var(--ink-soft); border-color:var(--ink-soft);}
.stButton > button:focus-visible{outline:3px solid var(--pen); outline-offset:2px;}
[data-testid="stForm"]{background:var(--sheet); border:2px solid var(--ink); border-radius:6px; padding:clamp(16px,4vw,24px);
  box-shadow:6px 6px 0 rgba(29,58,143,.12);}
[data-testid="stAudioInput"]{background:var(--sheet); border:2px solid var(--ink); border-radius:6px;}
[data-testid="stExpander"] details{border-radius:6px; border:2px solid var(--ink); background:var(--sheet);}
.stTabs [data-baseweb="tab-list"]{gap:20px; background:transparent;}
.stTabs [aria-selected="true"]{color:var(--ink) !important; font-weight:800;}
.stTabs [data-baseweb="tab-highlight"]{background:var(--pen); height:3px;}
@media (prefers-reduced-motion: reduce){*{transition:none !important; animation:none !important;}}
</style>
"""
 
RTL_CSS = """
<style>
.stApp, .stMarkdown, [data-testid="stForm"], [data-testid="stExpander"],
.stTextInput, .stTextArea, .stSelectbox, .stSlider, .stRadio, .stAlert, h1, h2, h3 {direction:rtl; text-align:right;}
.stTabs [data-baseweb="tab-list"]{direction:rtl;}
</style>
"""
 
 
def esc(s) -> str:
    return _html.escape(str(s))
 
 
def put(markup: str) -> None:
    st.markdown(markup, unsafe_allow_html=True)
 
 
def mark_fillers(transcript: str, fillers: list) -> str:
    """Escape the transcript and circle each filler word in it."""
    text = esc(transcript)
    words = sorted({w.strip() for w in fillers if w and w.strip()}, key=len, reverse=True)
    for w in words:
        text = re.sub(re.escape(esc(w)), lambda m: f"<mark>{m.group(0)}</mark>", text)
    return text
 
 
def show_feedback(t, fb) -> None:
    score = max(0, min(10, int(fb["score"])))
    lis = lambda xs: "".join(f"<li>{esc(x)}</li>" for x in xs)
    star = fb["star"]
    star_cells = "".join(
        f'<span><i class="{"tick" if star[k] else ""}"></i>{esc(t["star_names"][k])}</span>'
        for k in ("situation", "task", "action", "result")
    )
    note = f'<div class="small">{esc(t["fill_note"])}</div>' if fb["filler_words"] else ""
    put(
        f'<div class="marked"><div class="grade"><div><b>{score}</b><small>{esc(t["of10"])}</small></div></div>'
        f'<div class="ans" dir="auto"><span class="a">{esc(t["a_mark"])}</span>{mark_fillers(fb["transcript"], fb["filler_words"])}</div>{note}'
        f'<div class="notes"><div class="good"><h4>{esc(t["strengths"])}</h4><ul>{lis(fb["strengths"])}</ul></div>'
        f'<div class="fix"><h4>{esc(t["improve"])}</h4><ul>{lis(fb["improvements"])}</ul></div></div>'
        f'<div class="star">{star_cells}</div><div class="small">{esc(t["star"])}: {esc(star["note"])}</div>'
        f'<div class="penline">{esc(fb["delivery"])}</div></div>'
    )
    with st.expander(t["better"]):
        st.write(fb["better_answer"])
 
 
def question_card(t, q, i, n) -> None:
    boxes = "".join(
        f'<span class="{"now" if k == i else ""} {"tick" if k < i else ""}"></span>' for k in range(n)
    )
    put(
        f'<div class="q"><div class="num">{esc(t["question"].format(i=i + 1, n=n))}</div>'
        f'<h1 dir="auto">{esc(q["question"])}</h1><span class="cat">{esc(q["category"])}</span>'
        f'<div class="note">{esc(t["look_for"])}: {esc(q["what_they_look_for"])}</div>'
        f'<div class="boxes">{boxes}</div></div>'
    )
 
 
# ------------------------------------------------------------------- app ---
st.set_page_config(page_title="Interview Coach", layout="wide", initial_sidebar_state="collapsed")
 
ss = st.session_state
for k, v in {"questions": [], "idx": 0, "answers": [], "report": None,
             "session_id": None, "interview_lang": None, "count_started": 0}.items():
    ss.setdefault(k, v)
 
lang_choice = st.radio("Language", ["العربية", "English"], horizontal=True, label_visibility="collapsed")
L = "ar" if lang_choice == "العربية" else "en"
t = TEXT[L]
put(CSS)
if L == "ar":
    put(RTL_CSS)
put(f'<div class="sheet-head" dir="{t["dir"]}"><b>{esc(t["brand"])}</b><span>{datetime.now():%Y/%m/%d}</span></div>')
 
tab_mock, tab_hist = st.tabs([t["tab_mock"], t["tab_history"]])
 
with tab_mock:
    # ---- landing + setup
    if not ss.questions:
        left, right = st.columns([1.05, 1], gap="large")
        left.markdown(
            f'<div class="q"><div class="num">{esc(t["q_mark"])}</div>'
            f'<h1>{esc(t["hero_q"])}</h1></div>'
            f'<p class="lead">{esc(t["hero_lead"])}</p>'
            '<ol class="howto">' + "".join(f"<li>{esc(x)}</li>" for x in t["how"]) + '</ol>'
            + (f'<p class="small">{esc(t["privacy"])}</p>' if PUBLIC else ""),
            unsafe_allow_html=True,
        )
        with right.form("setup"):
            st.markdown(f"**{t['setup']}**")
            c1, c2 = st.columns(2)
            role = c1.text_input(t["role"], value=t["role_default"])
            company = c2.text_input(t["company"], placeholder=t["company_ph"])
            c1, c2 = st.columns(2)
            level = c1.selectbox(t["level"], t["levels"])
            itype = c2.selectbox(t["type"], t["types"])
            count = st.slider(t["count"], 3, 10, 5)
            with st.expander(t["more"]):
                cv = st.text_area(t["cv"], height=120)
            if PUBLIC:
                api_key, model = PUBLIC_KEY, DEFAULT_MODEL
            else:
                with st.expander(t["advanced"]):
                    api_key = st.text_input(t["api_key"], value=os.environ.get("GEMINI_API_KEY", ""),
                                            type="password", help=t["api_help"])
                    model = st.text_input(t["model"], value=DEFAULT_MODEL)
            started = st.form_submit_button(t["start"], type="primary", use_container_width=True)
        if started:
            cfg = {"role": role, "company": company, "level": level, "type": itype, "count": count, "cv": cv}
            if not api_key:
                right.warning(t["no_key"])
            elif PUBLIC and ss.count_started >= PUBLIC_MAX_INTERVIEWS:
                right.warning(t["limit"].format(n=PUBLIC_MAX_INTERVIEWS))
            else:
                with right, st.spinner(t["thinking"]):
                    try:
                        client = genai.Client(api_key=api_key)
                        ss.questions = generate_questions(client, model, t["lang_name"], cfg)
                        ss.update(idx=0, answers=[], report=None, session_id=uuid.uuid4().hex[:8],
                                  interview_lang=L, cfg=cfg, api_key=api_key, model=model,
                                  count_started=ss.count_started + 1)
                        st.rerun()
                    except Exception as e:
                        right.error(t["error"].format(e=e))
 
    # ---- interview in progress
    elif ss.report is None:
        it = TEXT[ss.interview_lang]  # model output stays in the interview's language
        if ss.interview_lang != L:
            st.info(t["lang_changed"])
        client = genai.Client(api_key=ss.api_key)
        total = len(ss.questions)
        q = ss.questions[ss.idx]
        left, right = st.columns([1, 1.15], gap="large")
        with left:
            question_card(t, q, ss.idx, total)
 
        if len(ss.answers) <= ss.idx:
            with left:
                audio = st.audio_input(t["record"], key=f"audio_{ss.session_id}_{ss.idx}")
                go = st.button(t["evaluate"], type="primary", disabled=audio is None, use_container_width=True)
                skip = st.button(t["skip"], use_container_width=True)
            with right:
                put(f'<div class="sec">{esc(t["before_title"])}</div><ol class="howto">'
                    + "".join(f"<li>{esc(x)}</li>" for x in t["before_tips"]) + "</ol>")
                if go:
                    with st.spinner(t["listening"]):
                        try:
                            fb = evaluate_answer(client, ss.model, it["lang_name"], ss.cfg, q,
                                                 audio.getvalue(), audio.type or "audio/wav")
                            ss.answers.append({"question": q["question"], "feedback": fb})
                            st.rerun()
                        except Exception as e:
                            st.error(t["error"].format(e=e))
            if skip:
                ss.answers.append({"question": q["question"], "skipped": True})
                st.rerun()
        else:
            a = ss.answers[ss.idx]
            last = ss.idx == total - 1
            with right:
                if not a.get("skipped"):
                    show_feedback(t, a["feedback"])
                nxt = st.button(t["finish"] if last else t["next"], type="primary", use_container_width=True)
                if nxt:
                    if not last:
                        ss.idx += 1
                        st.rerun()
                    with st.spinner(t["writing"]):
                        try:
                            ss.report = final_report(client, ss.model, it["lang_name"], ss.cfg, ss.answers)
                            add_history({
                                "id": ss.session_id, "date": datetime.now().strftime("%Y-%m-%d %H:%M"),
                                "role": ss.cfg["role"], "company": ss.cfg["company"], "type": ss.cfg["type"],
                                "answers": ss.answers, "report": ss.report,
                            })
                            st.rerun()
                        except Exception as e:
                            st.error(t["error"].format(e=e))
 
    # ---- final report
    else:
        r = ss.report
        score = max(0, min(10, int(r["overall_score"])))
        tips = "".join(f"<li>{esc(x)}</li>" for x in r["top_tips"])
        left, right = st.columns([1, 1.1], gap="large")
        with left:
            put(
                f'<div class="report"><div class="sec">{esc(t["report"])}</div>'
                f'<div class="marked"><div class="grade"><div><b>{score}</b><small>{esc(t["of10"])}</small></div></div>'
                f'<div class="stamp">{esc(r["verdict"])}</div><p>{esc(r["summary"])}</p></div></div>'
                f'<div class="sec">{esc(t["tips"])}</div><ol class="tips">{tips}</ol>'
            )
            if st.button(t["restart"], type="primary", use_container_width=True):
                ss.update(questions=[], answers=[], report=None, idx=0, interview_lang=None)
                st.rerun()
        with right:
            put(f'<div class="sec">{esc(t["answers"])}</div>')
            for i, a in enumerate(ss.answers, 1):
                label = t["skipped"] if a.get("skipped") else f"{a['feedback']['score']}/10"
                with st.expander(f"{i}. {a['question']}  ({label})"):
                    if not a.get("skipped"):
                        show_feedback(t, a["feedback"])
 
with tab_hist:
    history = load_history()
    if PUBLIC:
        put(f'<p class="small">{esc(t["session_note"])}</p>')
    if not history:
        st.info(t["no_history"])
    else:
        scores = [h["report"]["overall_score"] for h in history]
        put(
            '<div class="stats">'
            f'<div><b>{len(scores)}</b><span>{esc(t["done"])}</span></div>'
            f'<div><b>{max(scores)}/10</b><span>{esc(t["best"])}</span></div>'
            f'<div><b>{sum(scores) / len(scores):.1f}</b><span>{esc(t["avg"])}</span></div></div>'
        )
        if len(scores) > 1:
            put(f'<div class="sec">{esc(t["trend"])}</div>')
            st.line_chart(pd.Series(scores, index=range(1, len(scores) + 1)), color="#1D3A8F")
        for h in reversed(history):
            with st.expander(f"{h['date']}  {h['role']}  ({h['report']['overall_score']}/10)"):
                st.markdown(f"**{h['report']['verdict']}**")
                st.write(h["report"]["summary"])
                for tip in h["report"]["top_tips"]:
                    st.markdown(f"- {tip}")
        if st.button(t["delete_all"]):
            clear_history()
            st.rerun()
 
