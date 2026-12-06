# 📊 Learnlytics
 
**🌐 Live application:** [learning-analytics-wkwx.vercel.app](https://learning-analytics-wkwx.vercel.app/)
 
**Track what you learn, when you learn it, and how consistent you really are. A full-stack learning analytics dashboard that turns raw study logs into actionable insights.**
 
* **As a learner:** log study sessions (topic, date, hours), then see totals, charts, streaks, a consistency score and a monthly hours goal on one dashboard.
* **Under the hood:** a React single-page app talks to a FastAPI service that owns all calculations and database access.
 
## 📖 About the Project
 
Learnlytics (Learning Analytics) is a personal learning-tracker and analytics dashboard built to help you understand your own study habits over time. Instead of just logging what topics you studied, the app computes derived metrics — streaks, a consistency score, monthly goal progress, and topic-wise distribution — so you can see patterns in your learning behavior rather than just a raw list of entries.
 
The project is split into two independently deployable services: a **React SPA** for the UI and a **FastAPI** service that owns all business logic and persistence. This separation keeps the frontend simple (presentation and state) and the backend easy to test.
 
## ✨ Features
 
### 📝 Learning entries
 
- Create, edit and delete study log entries (topic, date, hours) from a modal form.
- Hours accept decimals in steps of 0.25 (for example 1.5) with a minimum of 0.25.
- All entries are listed in a sidebar with edit and delete icons, and toast messages confirm each action.
- Every change refreshes the dashboard analytics automatically.
 
### 📊 Dashboard
 
- 🧾 **Overview cards:** learning hours, skills developed, topics covered and consistency percentage at a glance.
- 📈 **Learning Overview:** a line chart of study hours over time, with total sessions and total hours.
- 📅 **Study Time chart:** a bar chart of study hours with a Daily / Weekly / Monthly switch (weeks start on Monday; months start on the 1st).
- 🥧 **Topic Breakdown:** a donut chart showing how your sessions are split across topics (number of sessions per topic).
- 🎯 **Skills Developed:** a radar chart of hours studied per skill/topic.
- 🔥 **Streak Tracking:** current consecutive-day streak and your all-time best streak.
- ✅ **Consistency Score:** the share of days in the current month on which you studied, shown as a progress ring with an encouraging message (also shown as a toast when the dashboard loads or refreshes).
- 🏁 **Monthly Goal:** set an hours goal and track this month's progress with a progress bar (completed hours / goal hours).
- 💡 **Smart Insights:** auto-generated observations — your top topic by hours, your total hours invested and how many different skills you are exploring.
 
## 🛠️ Tech stack
 
### Frontend
 
| Technology | Purpose |
| --- | --- |
| React 19 (Vite) | Frontend UI framework and development tooling |
| Tailwind CSS 3 | Utility-first CSS styling |
| Axios | HTTP client for API requests |
| Recharts | Line, bar, pie and radar charts |
| Framer Motion | Animations and transitions |
| React Icons | UI icons |
| React Toastify | Toast notifications |
| ESLint | Code linting |
 
### Backend
 
| Technology | Purpose |
| --- | --- |
| FastAPI | Backend API framework |
| SQLAlchemy 2 | ORM for database operations |
| Pydantic 2 | Data validation and API schemas |
| Uvicorn | ASGI server for running the FastAPI application |
| python-dotenv | Loads environment variables from `.env` |
| psycopg2-binary | PostgreSQL driver |
 
### Database
 
| Technology | Purpose |
| --- | --- |
| PostgreSQL (Supabase) | Production database |
| SQLite | Automatic fallback database for local development |
 
### Hosting and tooling
 
| Service | Purpose |
| --- | --- |
| Vercel | Frontend hosting (live application) |
| Vercel (`server/vercel.json`) | Backend configuration using `@vercel/python` |
| Supabase | Managed PostgreSQL database |
 
## 🧭 Architecture
 
```text
React client (Vite + Tailwind, Vercel)
      |  Axios  ->  VITE_API_URL (default http://localhost:8000)
      v
FastAPI API  (/learning, /analytics, /health)
      |
      v
SQLAlchemy  ->  PostgreSQL (Supabase)  or  SQLite fallback
```
 
1. The dashboard loads all analytics endpoints in parallel when the page opens and again after every add, edit or delete.
2. All calculations (totals, streaks, consistency, insights, grouping) run on the server; the client only displays the results.
3. Tables are created automatically on startup (`create_all`), so no manual migration is needed.
4. The database is chosen from `DATABASE_URL`. If it is not set, a local SQLite file `learning.db` is used.
5. CORS is open to all origins, so the client can be hosted anywhere.


### 🧮 How the metrics are calculated
 
- **Consistency Score** = distinct days studied in the current month ÷ days passed so far this month × 100. Messages: 80+ "Amazing consistency", 40+ "doing great", 20+ "Not bad", and no message below 20.
- **Best streak** = the longest run of consecutive study days ever logged.
- **Current streak** = consecutive study days counting back from today (it is 0 if nothing is logged today).
- **Monthly Goal progress** = hours logged since the 1st of the current month compared with the saved goal; the bar is capped at 100%.
- **Study Time** = hours summed per day, per week (Monday start) or per month, grouped on the server so it works on both PostgreSQL and SQLite.
 
## 🔧 Local setup
 
Requirements: Node.js and npm, Python 3.10 or newer. A PostgreSQL database is optional.
 
### 1. Clone the repository
 
```bash
git clone https://github.com/hema-code06/Learnlytics.git
cd Learnlytics
```
 
### 2. Backend
 
```bash
cd server
pip install -r requirements.txt
uvicorn main:app --reload
# Runs at http://localhost:8000
```
 
Optional: create `server/.env` to use PostgreSQL instead of SQLite.
 
```env
DATABASE_URL=postgresql://<user>:<password>@<host>:5432/<database>
```
 
> `DATABASE_URL` is optional for local development. If it isn't set, the API automatically falls back to a local SQLite file (`server/learning.db`), so the project runs with zero configuration.
 
### 3. Frontend
 
```bash
cd client
npm install
npm run dev
# Runs at http://localhost:5173
```
 
Optional: create `client/.env` if your API is not on `http://localhost:8000`.
 
```env
VITE_API_URL=http://localhost:8000
```
 
Other client scripts: `npm run build` (production build), `npm run preview` (preview the build) and `npm run lint`.
 
## 🚀 Deployment
 
### Frontend on Vercel
 
- Root directory: `client`
- Build command: `npm run build`, output directory: `dist`
- Set `VITE_API_URL` to the deployed backend URL in the project settings.
 
### Backend on Vercel
 
`server/vercel.json` builds `main.py` with `@vercel/python` and routes every request to it:
 
```json
{
  "version": 2,
  "builds": [{ "src": "main.py", "use": "@vercel/python" }],
  "routes": [{ "src": "/(.*)", "dest": "main.py" }]
}
```
 
- Set `DATABASE_URL` (for example a Supabase PostgreSQL URL) as an environment variable on the host.
- The API can also run on any host that supports Python, using `uvicorn main:app`.
- A hosted backend may take 10-20 seconds to wake up on the first request, which is why the dashboard shows a "Starting server" message.
 
## 🛡️ Security
 
- Request bodies are validated by Pydantic schemas (topic, date and hours types).
- Database access goes through SQLAlchemy, which uses parameterized queries.
- Unknown entry ids return a 404 instead of an error.
 
## ⏳ Known limitations
 
- There is no login: all data is shared by everyone who uses the same backend.
- Only one goal value is stored and reused every month, so past months' goals and progress are not kept.
- Hours and topic are not range-checked on the server; the minimum of 0.25 hours is enforced only in the form.
- The entry list is returned in database order, not sorted by date.
- Topic Breakdown counts sessions per topic, while Skills Developed shows hours per topic.
 
## 📈 Future improvements
 
- [ ] User authentication so the dashboard supports multiple accounts
- [ ] Persist and expose historical monthly-goal records (not just the current month)
- [ ] Caching (e.g. Redis) for analytics endpoints that aggregate large datasets
- [ ] Export functionality (CSV/PDF) for study logs and analytics summaries
- [ ] Tagging entries with difficulty or confidence level for richer insights
- [ ] Server-side validation (hours greater than 0, topic length limits)

---
 
*Built with ❤️ React · Vite · Tailwind CSS · FastAPI · SQLAlchemy · PostgreSQL · Supabase · Recharts*
 
