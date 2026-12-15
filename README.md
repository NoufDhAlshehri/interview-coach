# Interview Coach | مدرب المقابلات

**Practice job interviews out loud and get a hiring manager's feedback on every answer.**

**Live demo:** [nouf-interview-coach.streamlit.app](https://nouf-interview-coach.streamlit.app) <!-- replace with your real link after deploying -->

Interview Coach is an AI agent that runs a realistic mock interview for the role you choose. It asks one question at a time, listens to your spoken answer, and marks it up like an interviewer with a red pen: a score, what worked, what to improve, a STAR check, and your filler words circled. At the end you get a full report and a hiring verdict.

مدرب مقابلات بالذكاء الاصطناعي: تختارين الوظيفة، يسألك سؤال سؤال، تجاوبين بصوتك، ويصحح إجابتك مثل مقابِل حقيقي بالقلم الأحمر. درجة، ونقاط قوة، ووش تحسنين، وكلمات الحشو محوّطة، وتقرير كامل بالنهاية.

![Feedback screen](screenshots/feedback.png)

| Home | On mobile | Final report |
|---|---|---|
| ![](screenshots/home.png) | ![](screenshots/feedback-mobile.png) | ![](screenshots/report-mobile.png) |

## What it does

- **Questions tailored to you**: built from the role, company, level and interview type (behavioral, technical or mixed). Paste a summary of your CV and it asks about your own projects.
- **Voice answers**: record straight from the browser, in Arabic or English. Gemini transcribes and understands the audio directly.
- **Feedback on every answer**: a score out of 10, strengths, improvements, a STAR structure check, filler words circled in your transcript, notes on delivery and confidence, and a stronger version of your answer that stays true to what you actually said.
- **Final report**: overall score, a hiring verdict shown as a stamp, a summary and the 3 most useful tips for next time.
- **Progress tracking**: every interview is saved with a score chart over time.
- **Bilingual**: full Arabic (RTL) and English. Questions, feedback and suggested answers all follow the chosen language.
- **Responsive**: two columns on laptops, a single flow on phones.

## How it works

1. The app sends your interview settings to Gemini, which returns the questions as structured JSON.
2. Your recorded answer is sent to Gemini as audio together with the question and what the interviewer is looking for.
3. Gemini returns the transcript and the evaluation in a fixed JSON schema, which the app renders as the marked-up sheet.
4. After the last question, all answers and scores go back to Gemini for the final report.

## Tech stack

Python, Streamlit, Google Gemini API (`google-genai`) with structured JSON output and audio understanding, pandas, custom HTML/CSS.

## Run it locally

1. Get a free API key from [Google AI Studio](https://aistudio.google.com/apikey).
2. Install the requirements:
   ```
   pip install -r requirements.txt
   ```
3. Run:
   ```
   python -m streamlit run app.py
   ```
4. Open **Advanced settings** in the setup form, paste your key, pick a role and press **Start the interview**.

## Deploy your own copy

1. Fork this repository.
2. Sign in at [share.streamlit.io](https://share.streamlit.io) with GitHub and create an app from your fork, main file `app.py`.
3. In **Advanced settings**, add your key under **Secrets**:
   ```
   GEMINI_API_KEY = "your-key-here"
   ```
4. Deploy.

With a key in Secrets the app runs in public mode: visitors don't need a key, each visitor gets 3 interviews per session to protect the free quota, and history stays in the visitor's own session.

## Privacy

Recorded answers are sent only to the Gemini API to be evaluated and are not stored by the app. When you run it locally, your history is saved on your own computer in `history.json`, which is excluded from git.

## Author

Built by **Nouf Alshehri**, Computer Science graduate. [GitHub](https://github.com/NoufDhAlshehri) | [Portfolio](https://noufdhalshehri.github.io/nouf-md/)
