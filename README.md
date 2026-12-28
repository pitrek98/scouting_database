# Scout Notes to SQL

An AI-powered football scouting application built with **Streamlit**, **SQLite**, **Pydantic**, and **Google Gemini API**.

The application demonstrates an end-to-end data engineering and analytics workflow: transforming unstructured, free-text scouting notes (in Polish or English) into structured, validated records inside a relational SQLite database, and enabling safe, natural-language querying via **Text-to-SQL**.

## Features

- **Notes to SQL (Structured Extraction):** Parses raw scouting reports into strict, schema-validated fields (`player_name`, `club`, `age`, `position`, `preferred_foot`, `rating`, `strengths`, `weaknesses`, `recommendation`) using Pydantic and Gemini's structured output.
- **Quick Demo Samples:** Includes pre-written Polish and English sample notes inside the **Add Scout Report** tab so reviewers can test extraction without typing from scratch.
- **Human-in-the-Loop Validation:** Displays extracted fields in an editable confirmation form before committing new records to the database.
- **Ask the Database (Text-to-SQL):** Converts natural-language questions into read-only SQLite `SELECT` / `WITH` queries, displays the generated SQL for transparency, and blocks destructive statements (`INSERT`, `UPDATE`, `DELETE`, `DROP`, etc.).
- **Database Browser & Export:** Provides a full view of all stored scouting reports with one-click CSV export.
- **Pre-Seeded Dataset:** Comes with a standalone `seed_db.py` script containing 50 realistic scouting reports across multiple positions, age groups, and Polish leagues.

## Try it online
The app runs at https://scouting-database.streamlit.app/. Test it anytime

## Run locally

### Create and activate a Python 3.12 virtual environment

**Windows (PowerShell):**

```powershell
py -3.12 -m venv venv
.\venv\Scripts\Activate.ps1
```

**macOS / Linux:**

```bash
python3.12 -m venv venv
source venv/bin/activate
```

### Install dependencies

```bash
pip install -r requirements.txt
```

### Configure the Gemini API key

Create a `.streamlit/secrets.toml` file in the project root:

```toml
GEMINI_API_KEY = "YOUR_GEMINI_API_KEY"
```

*(Alternatively, you can paste the key directly into the password input in the sidebar at runtime.)*

### Run the application

```bash
streamlit run app.py
```

The app will open automatically in your browser at `http://localhost:8501`.

## Project Structure

* `app.py` – Main Streamlit application (extraction form, Text-to-SQL interface, database browser).
* `seed_db.py` – Standalone script to initialize and populate `scouting.db` with 50 sample records.
* `requirements.txt` – Python dependencies.

## Tech Stack

* **UI & Hosting:** Streamlit
* **Database:** SQLite (`sqlite3`)
* **Data Validation & Processing:** Pydantic, Pandas
* **AI / LLM:** Google Gemini API (`google-genai`)
