# Interview Coach · مدرب المقابلات

An AI agent that runs realistic mock job interviews. It asks you questions for the role you choose, **records your spoken answer**, transcribes it, and gives you hiring-manager style feedback. At the end you get a full interview report, and every session is saved so you can track your progress.

وكيل ذكاء اصطناعي يسوي لك مقابلات وظيفية تجريبية: يسألك، يسجل إجابتك بصوتك، ويعطيك ملاحظات مثل مدير التوظيف، ويحفظ كل مقابلة عشان تشوفين تقدمك.

## Screenshots

| Home | Feedback | Report (mobile) |
|---|---|---|
| ![](screenshots/home.png) | ![](screenshots/feedback.png) | ![](screenshots/report-mobile.png) |

## Features

- **Tailored questions**: generated for your role, company, level and interview type (behavioral, technical or mixed). Paste your CV summary and it asks about your own projects.
- **Voice answers**: record straight from the browser. Gemini transcribes the audio, Arabic or English.
- **Feedback on every answer**: a 1–10 score, strengths, what to improve, a STAR structure check, filler words, delivery and confidence notes, and a stronger version of your answer that stays true to what you said.
- **Final report**: overall score, a hiring verdict, a summary and the top 3 tips for next time.
- **Progress tracking**: sessions are saved locally in `history.json` with a score chart over time.
- **Bilingual**: Arabic (RTL) and English. Questions, feedback and the stronger answer all follow the chosen language.
- **Design**: an interviewer's evaluation sheet. Lined paper and blue ink, feedback marked up in red pen with filler words circled, and the final verdict as a stamp. Responsive for phones, tablets and laptops.

## Tech stack

Python · Streamlit · Google Gemini API (`google-genai`) with structured JSON output · audio understanding · pandas

## Run it

1. Get a free API key from [Google AI Studio](https://aistudio.google.com/apikey).
2. Install:
   ```
   pip install -r requirements.txt
   ```
3. Run:
   ```
   python -m streamlit run app.py
   ```
4. Paste your key in the sidebar (or set the `GEMINI_API_KEY` environment variable), pick a role and press **Start interview**.

The model name is editable in the sidebar if Google releases a newer one.

## Publish it (free) on Streamlit Community Cloud

1. Upload this folder to a public GitHub repository.
2. Sign in at [share.streamlit.io](https://share.streamlit.io) with GitHub and choose **Create app**.
3. Pick the repository, branch `main` and main file `app.py`.
4. Open **Advanced settings** and add your key under **Secrets**:
   ```
   GEMINI_API_KEY = "your-key-here"
   ```
5. Deploy. You get a public link to share.

When a key is set in Secrets the app runs in public mode: visitors don't need a key, each visitor is limited to 3 interviews per session to protect the free quota, and history is kept only for the visitor's session.

## Privacy

Your recordings are sent only to the Gemini API for evaluation. Your history stays on your own computer in `history.json`, which is excluded from git.
