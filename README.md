# AI-Powered Emotional Support Chatbot

A Flask and SQLite web app with user authentication, emotion-aware chat replies, saved history, and a responsive WhatsApp-style interface.

## Features

- Signup, login, logout, and session handling
- Emotion detection for happy, sad, angry, and neutral messages
- Supportive chatbot replies with optional OpenAI integration
- Crisis-safe fallback response
- Saved chat history with timestamps
- Dynamic avatar that changes with detected mood

## Project Structure

- `backend/` Flask app, route handlers, database helpers, emotion logic, and response generation
- `database/` SQLite schema and generated database file
- `frontend/` HTML, CSS, and JavaScript for the UI

## Setup

1. Create and activate a virtual environment.
2. Install dependencies:

   ```bash
   pip install -r requirements.txt
   python -m textblob.download_corpora
   ```

3. Optional: copy `.env.example` to `.env` and set your values.
4. Start the app:

   ```bash
   cd backend
   flask --app app run
   ```

5. Open `http://127.0.0.1:5000`

## Notes

- The app uses rule-based responses by default.
- If `textblob` is not installed yet, the app still runs with keyword-based emotion detection as a fallback.
- If `OPENAI_API_KEY` is set, it will attempt to generate replies with OpenAI and fall back gracefully if unavailable.

## Public Deployment

### Render

1. Push this project to a GitHub repository.
2. Sign in to [Render](https://render.com/).
3. Create a new Web Service from your GitHub repo.
4. Use these settings:

   ```text
   Build Command: pip install -r requirements.txt && python -m textblob.download_corpora
   Start Command: cd backend && gunicorn app:app
   ```

5. Add environment variables:
   - `FLASK_SECRET_KEY`
   - `OPENAI_API_KEY` (optional)

6. Deploy the service.
7. Render will generate a public link such as:

   ```text
   https://emotional-support-chatbot.onrender.com
   ```

### Important

- SQLite works for demos and college projects, but hosted SQLite storage may be limited or ephemeral depending on the platform plan.
- For a more reliable public app, later you can switch to PostgreSQL.
