import sqlite3
import json
import re
from typing import Optional
import pandas as pd
import streamlit as st
from pydantic import BaseModel, Field
from google import genai
from google.genai import types

# ---------------------------------------------------------
# 1. PAGE CONFIG
# ---------------------------------------------------------
st.set_page_config(
    page_title="Scout Notes to SQL | AI Scouting Hub",
    layout="wide"
)

DB_PATH = "scouting.db"
MODEL_NAME = "gemini-3.5-flash-lite"

# ---------------------------------------------------------
# 2. DATABASE INITIALIZATION (SQLite)
# ---------------------------------------------------------
def get_conn():
    return sqlite3.connect(DB_PATH)

def init_db():
    with get_conn() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS scout_reports (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                player_name TEXT NOT NULL,
                club TEXT,
                age INTEGER,
                position TEXT,
                preferred_foot TEXT,
                match_context TEXT,
                rating REAL,
                strengths TEXT,
                weaknesses TEXT,
                recommendation TEXT,
                raw_note TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        # Seed sample data only if table is empty
        count = conn.execute("SELECT COUNT(*) FROM scout_reports").fetchone()[0]
        if count == 0:
            samples = [
                (
                    "Kacper Nowak", "Warta Poznań", 20, "RW", "Left",
                    "vs Raków Częstochowa (Away)", 8.0,
                    "Explosive 1v1 dribbling, cuts inside effectively, high pressing work rate",
                    "Right foot crossing, aerial duels",
                    "Sign",
                    "Watched Kacper Nowak (Warta, 20yo, left-footed RW) vs Raków. Very sharp in 1v1, cuts inside onto his left. Works hard off the ball. Weak right foot and loses headers. Rating 8/10, definitely sign."
                ),
                (
                    "Tomasz Zieliński", "Miedź Legnica", 23, "CDM", "Right",
                    "vs Wisła Kraków (Home)", 7.2,
                    "Line-breaking passes, calm under pressure, strong positional awareness",
                    "Lacks recovery pace in transitions, occasional reckless tackles",
                    "Monitor",
                    "Tomasz Zieliński, 23, right-footed CDM from Miedź. Great vision and line-breaking passes against Wisła. Calm on the ball, but a bit slow on counters and dives into tackles. 7.2/10, keep monitoring."
                ),
                (
                    "Marek Kowal", "Górnik Zabrze", 19, "LB", "Left",
                    "vs Legia Warszawa (Home)", 7.6,
                    "High stamina, overlapping runs, accurate early crosses",
                    "Defending the back post, positioning against quick wingers",
                    "Shortlist",
                    "Marek Kowal (19, LB, Górnik Zabrze, left-footed). Non-stop running up the flank, dangerous early crosses. Struggled defending the back post vs Legia. 7.6/10, add to shortlist."
                ),
            ]
            conn.executemany("""
                INSERT INTO scout_reports (
                    player_name, club, age, position, preferred_foot,
                    match_context, rating, strengths, weaknesses, recommendation, raw_note
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, samples)
        conn.commit()

init_db()

# ---------------------------------------------------------
# 3. PYDANTIC SCHEMA FOR STRUCTURED EXTRACTION
# ---------------------------------------------------------
class ScoutReportSchema(BaseModel):
    player_name: str = Field(description="Full name of the player")
    club: Optional[str] = Field(default=None, description="Current club")
    age: Optional[int] = Field(default=None, description="Player age as an integer")
    position: Optional[str] = Field(
        default=None,
        description="Standardized short code: GK, CB, LB, RB, LWB, RWB, CDM, CM, CAM, LW, RW, ST"
    )
    preferred_foot: Optional[str] = Field(
        default=None,
        description="One of: Left, Right, Both, or null if not mentioned"
    )
    match_context: Optional[str] = Field(default=None, description="Opponent / venue if mentioned")
    rating: Optional[float] = Field(default=None, description="Numerical rating on a 1.0 - 10.0 scale")
    strengths: Optional[str] = Field(default=None, description="Comma-separated key strengths")
    weaknesses: Optional[str] = Field(default=None, description="Comma-separated key weaknesses")
    recommendation: Optional[str] = Field(
        default="Monitor",
        description="One of: Sign, Shortlist, Monitor, Reject"
    )

# ---------------------------------------------------------
# 4. API KEY HANDLING
# ---------------------------------------------------------
st.title("Scout Notes to SQL")
st.caption("Convert unstructured scouting notes into a relational SQLite database and query it using Text-to-SQL.")

api_key = st.secrets.get("GEMINI_API_KEY", "")
if not api_key:
    with st.sidebar:
        st.subheader("Configuration")
        api_key = st.text_input("Gemini API Key", type="password")

def get_client():
    if not api_key:
        st.warning("Please provide your Gemini API key in `.streamlit/secrets.toml` or the sidebar.")
        st.stop()
    return genai.Client(api_key=api_key)

def is_safe_select_sql(sql: str) -> bool:
    """Allow only single read-only SELECT/WITH queries."""
    cleaned = sql.strip().rstrip(";")
    if ";" in cleaned:
        return False
    upper = cleaned.upper()
    if not (upper.startswith("SELECT") or upper.startswith("WITH")):
        return False
    forbidden = r"\b(INSERT|UPDATE|DELETE|DROP|ALTER|CREATE|REPLACE|ATTACH|DETACH|PRAGMA|VACUUM)\b"
    if re.search(forbidden, upper):
        return False
    return True

def get_schema_text() -> str:
    with get_conn() as conn:
        row = conn.execute(
            "SELECT sql FROM sqlite_master WHERE type='table' AND name='scout_reports'"
        ).fetchone()
    return row[0] if row else ""

# ---------------------------------------------------------
# 5. MAIN TABS
# ---------------------------------------------------------
tab_add, tab_query, tab_db = st.tabs([
    "Add Scout Report (Notes -> SQL)",
    "Ask the Database (Text-to-SQL)",
    "Database Browser"
])

# --- TAB 1: NOTES -> STRUCTURED SQL RECORD ---
with tab_add:
    st.subheader("Extract structured scouting record from free text")
    raw_note = st.text_area(
        "Paste raw scout note (English or Polish):",
        height=160,
        placeholder="e.g. Oglądałem Jana Kowalskiego z Lecha II (18 lat, lewonożny lewy obrońca) przeciwko Polonii. Bardzo szybki, dobre wrzutki z biegu, ale słaby w powietrzu i za często łapie kartki. Ocena 7.4/10, warto monitorować."
    )

    if st.button("Extract with AI", type="primary"):
        if not raw_note.strip():
            st.warning("Please paste a note first.")
        else:
            client = get_client()
            with st.spinner("Parsing note into structured fields..."):
                try:
                    prompt = (
                        "Extract structured scouting information from the following note. "
                        "Translate strengths, weaknesses, and match_context into concise English. "
                        "Use null for any missing fields. Do not invent facts.\n\n"
                        f"Note:\n{raw_note}"
                    )
                    response = client.models.generate_content(
                        model=MODEL_NAME,
                        contents=prompt,
                        config=types.GenerateContentConfig(
                            response_mime_type="application/json",
                            response_schema=ScoutReportSchema,
                        ),
                    )
                    parsed = json.loads(response.text)
                    st.session_state["parsed_report"] = parsed
                    st.session_state["parsed_raw_note"] = raw_note
                    st.success("Fields extracted. Review and confirm before saving to SQLite.")
                except Exception as e:
                    st.error(f"Extraction error: {e}")

    if "parsed_report" in st.session_state:
        p = st.session_state["parsed_report"]
        st.divider()
        st.subheader("Review extracted record")

        with st.form("confirm_report_form"):
            c1, c2, c3 = st.columns(3)
            with c1:
                f_name = st.text_input("Player name", value=p.get("player_name") or "")
                f_club = st.text_input("Club", value=p.get("club") or "")
                f_age = st.number_input("Age", min_value=14, max_value=45, value=int(p["age"]) if p.get("age") else 20)
            with c2:
                f_pos = st.text_input("Position (e.g. RW, CDM, LB)", value=p.get("position") or "")
                foot_opts = ["", "Left", "Right", "Both"]
                curr_foot = p.get("preferred_foot") if p.get("preferred_foot") in foot_opts else ""
                f_foot = st.selectbox("Preferred foot", foot_opts, index=foot_opts.index(curr_foot))
                f_rating = st.number_input("Rating (1-10)", min_value=1.0, max_value=10.0, value=float(p["rating"]) if p.get("rating") else 7.0, step=0.1)
            with c3:
                rec_opts = ["Sign", "Shortlist", "Monitor", "Reject"]
                curr_rec = p.get("recommendation") if p.get("recommendation") in rec_opts else "Monitor"
                f_rec = st.selectbox("Recommendation", rec_opts, index=rec_opts.index(curr_rec))
                f_match = st.text_input("Match context", value=p.get("match_context") or "")

            f_str = st.text_area("Strengths", value=p.get("strengths") or "", height=80)
            f_weak = st.text_area("Weaknesses", value=p.get("weaknesses") or "", height=80)

            submitted = st.form_submit_button("Save to SQLite Database", type="primary")
            if submitted:
                if not f_name.strip():
                    st.error("Player name is required.")
                else:
                    with get_conn() as conn:
                        conn.execute("""
                            INSERT INTO scout_reports (
                                player_name, club, age, position, preferred_foot,
                                match_context, rating, strengths, weaknesses, recommendation, raw_note
                            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                        """, (
                            f_name.strip(), f_club.strip() or None, int(f_age),
                            f_pos.strip().upper() or None, f_foot or None,
                            f_match.strip() or None, float(f_rating),
                            f_str.strip() or None, f_weak.strip() or None,
                            f_rec, st.session_state.get("parsed_raw_note", "")
                        ))
                        conn.commit()
                    del st.session_state["parsed_report"]
                    del st.session_state["parsed_raw_note"]
                    st.success(f"Saved **{f_name}** to `scouting.db`.")

# --- TAB 2: TEXT-TO-SQL ---
with tab_query:
    st.subheader("Query scouting database using natural language")
    question = st.text_input(
        "Ask a question (English or Polish):",
        placeholder="e.g. Show all left-footed players under 22 rated at least 7.5, sorted by rating"
    )

    if st.button("Run Text-to-SQL", type="primary"):
        if not question.strip():
            st.warning("Please enter a question.")
        else:
            client = get_client()
            schema_sql = get_schema_text()
            with st.spinner("Generating and executing SQL query..."):
                try:
                    sql_prompt = f"""
You are a senior SQLite data engineer.
Convert the user's question into a single, valid, read-only SQLite SELECT query for the table below.

Rules:
- Return ONLY the raw SQL query without markdown fences, backticks, or explanations.
- Only use SELECT or WITH. Never modify data.
- Use case-insensitive matching (LIKE '%...%' or LOWER(...)) for text filters like club, strengths, weaknesses, or position.
- Table schema:
{schema_sql}

User question: {question}
"""
                    response = client.models.generate_content(
                        model=MODEL_NAME,
                        contents=sql_prompt
                    )
                    generated_sql = response.text.strip()
                    generated_sql = re.sub(r"^```(?:sql)?|```$", "", generated_sql, flags=re.IGNORECASE).strip()

                    st.markdown("**Generated SQL:**")
                    st.code(generated_sql, language="sql")

                    if not is_safe_select_sql(generated_sql):
                        st.error("Blocked: only single read-only SELECT queries are allowed.")
                    else:
                        with get_conn() as conn:
                            df_res = pd.read_sql_query(generated_sql, conn)
                        st.success(f"Query returned {len(df_res)} row(s).")
                        st.dataframe(df_res, use_container_width=True, hide_index=True)

                except Exception as e:
                    st.error(f"SQL / AI error: {e}")

# --- TAB 3: DATABASE BROWSER ---
with tab_db:
    st.subheader("All saved scouting reports")
    with get_conn() as conn:
        all_df = pd.read_sql_query(
            "SELECT id, player_name, club, age, position, preferred_foot, rating, recommendation, strengths, weaknesses, match_context, created_at FROM scout_reports ORDER BY id DESC",
            conn
        )
    st.dataframe(all_df, use_container_width=True, hide_index=True)
    csv = all_df.to_csv(index=False).encode("utf-8")
    st.download_button("Download CSV", data=csv, file_name="scout_reports.csv", mime="text/csv")