import sqlite3

DB_PATH = "scouting.db"

SAMPLE_REPORTS = [
    ("Kacper Nowak", "Warta Poznań", 20, "RW", "Left", "vs Raków Częstochowa (Away)", 8.0, "Explosive 1v1 dribbling, cuts inside effectively, high pressing work rate", "Right foot crossing, aerial duels", "Sign"),
    ("Tomasz Zieliński", "Miedź Legnica", 23, "CDM", "Right", "vs Wisła Kraków (Home)", 7.2, "Line-breaking passes, calm under pressure, strong positional awareness", "Lacks recovery pace in transitions, occasional reckless tackles", "Monitor"),
    ("Marek Kowal", "Górnik Zabrze", 19, "LB", "Left", "vs Legia Warszawa (Home)", 7.6, "High stamina, overlapping runs, accurate early crosses", "Defending the back post, positioning against quick wingers", "Shortlist"),
    ("Piotr Kamiński", "Jagiellonia II", 18, "CAM", "Left", "vs Świt Skolwin (Away)", 8.3, "Exceptional close control, creative through balls, sharp set-piece delivery", "Physicality in duels, tracking back in defensive transitions", "Sign"),
    ("Dawid Lewandowski", "Ruch Chorzów", 22, "CB", "Left", "vs Arka Gdynia (Home)", 7.9, "Dominant aerial presence, progressive left-footed passing, composed under press", "Turning speed against nimble strikers", "Shortlist"),
    ("Szymon Wójcik", "Termalica Nieciecza", 24, "RB", "Right", "vs GKS Tychy (Away)", 6.8, "Disciplined defending, reliable short passing, good stamina", "Limited attacking output, hesitant in 1v1 take-ons", "Monitor"),
    ("Adam Wiśniewski", "Motor Lublin", 21, "LW", "Right", "vs Śląsk Wrocław (Away)", 8.1, "Blistering pace in behind, sharp diagonal runs, effective counter-pressing", "Decision making in the final third, inconsistent finishing", "Shortlist"),
    ("Filip Dąbrowski", "Odra Opole", 25, "GK", "Right", "vs Chrobry Głogów (Home)", 7.1, "Strong shot-stopping reflexes, commanding inside the six-yard box", "Distribution under high press, occasional misjudged long balls", "Monitor"),
    ("Krzysztof Mazur", "Polonia Warszawa", 26, "ST", "Right", "vs Wisła Kraków (Away)", 6.0, "Hold-up play with back to goal, physical strength", "Lack of mobility, poor pressing intensity, low shot volume", "Reject"),
    ("Bartosz Krawczyk", "Widzew Łódź", 20, "CM", "Both", "vs Cracovia (Home)", 8.5, "Press-resistant, ambidextrous passing range, high defensive recovery rate", "Shooting from distance, occasional over-dribbling in deep areas", "Sign"),
    ("Patryk Jankowski", "Chrobry Głogów", 23, "RWB", "Right", "vs Stal Mielec (Home)", 6.4, "High running volume, aggressive tackling in wide areas", "Final ball accuracy, defensive recovery after turnovers", "Reject"),
    ("Mateusz Pawlak", "Znicz Pruszków", 19, "ST", "Left", "vs Kotwica Kołobrzeg (Away)", 7.7, "Intelligent movement in the penalty box, quick release shots, relentless pressing", "Aerial duels, right-foot finishing", "Shortlist"),
    ("Jakub Piotrowski", "Lech II Poznań", 18, "CDM", "Right", "vs Olimpia Elbląg (Home)", 7.5, "Tactical discipline, clean interceptions, progressive ground passing", "Needs more upper-body strength in duels", "Shortlist"),
    ("Kamil Grabowski", "Arka Gdynia", 24, "CB", "Right", "vs Wisła Płock (Away)", 7.0, "Strong tackling, vocal organizer, solid in low block", "Struggles when defending high line against pace", "Monitor"),
    ("Oskar Nowakowski", "Stal Rzeszów", 17, "LW", "Left", "vs Polonia Bytom (Home)", 8.2, "Fearless dribbling, rapid acceleration, draws frequent fouls", "Defensive tracking, final-third composure", "Sign"),
    ("Michał Zając", "Wisła Płock", 21, "CM", "Right", "vs GKS Katowice (Away)", 7.8, "Box-to-box engine, progressive carries, strong ball retention", "Long-range shooting accuracy, weak-foot switches", "Shortlist"),
    ("Rafał Król", "Korona Kielce", 27, "RB", "Right", "vs Piast Gliwice (Home)", 6.2, "Experienced positioning, aggressive pressing on touchline", "Declining recovery pace, poor crossing under pressure", "Reject"),
    ("Wojciech Dudek", "ŁKS Łódź", 22, "GK", "Left", "vs Bruk-Bet Termalica (Away)", 7.6, "Composed left-footed distribution, sweeps behind high line effectively", "Handling high crosses in traffic", "Shortlist"),
    ("Igor Szymański", "Zagłębie II Lubin", 19, "RW", "Left", "vs KKS Kalisz (Home)", 7.9, "Explosive first step, dangerous cutbacks, high off-ball work rate", "Defensive awareness at the far post", "Shortlist"),
    ("Dominik Wieczorek", "GKS Tychy", 25, "CB", "Right", "vs Miedź Legnica (Away)", 6.5, "Physical presence, blocks shots reliably", "Slow ball circulation, frequent long-ball clearances", "Reject"),
    ("Karol Stępień", "Śląsk Wrocław", 20, "LWB", "Left", "vs Jagiellonia (Home)", 8.1, "Relentless overlaps, sharp whipped crosses, recovers quickly", "1v1 defending against inverted wingers", "Sign"),
    ("Łukasz Wróbel", "Radomiak Radom", 24, "ST", "Right", "vs Raków Częstochowa (Away)", 6.9, "Good link-up play, attacks near post aggressively", "Inconsistent finishing inside the box", "Monitor"),
    ("Sebastian Górski", "Pogoń II Szczecin", 18, "CAM", "Both", "vs Skra Częstochowa (Home)", 8.4, "Two-footed playmaking, sharp half-turn dribbling, high creative output", "Off-ball pressing triggers, physical duels", "Sign"),
    ("Grzegorz Michalski", "Puszcza Niepołomice", 26, "CB", "Right", "vs Cracovia (Away)", 6.6, "Dominates aerial duels, excels in set-piece defending", "Uncomfortable receiving under high press", "Monitor"),
    ("Adrian Sikora", "Stal Mielec", 22, "CM", "Left", "vs Widzew Łódź (Home)", 7.4, "Smooth ball progression, reliable short-to-medium passing", "Lacks physical edge in second-ball battles", "Monitor"),
    ("Damian Kołodziej", "Wisła Kraków", 23, "RW", "Left", "vs Arka Gdynia (Home)", 7.8, "Clinical curling shots, smart movement into half-spaces", "Right-foot crossing, tracking opposing fullback", "Shortlist"),
    ("Marcin Lis", "Piast Gliwice", 25, "CDM", "Right", "vs Górnik Zabrze (Away)", 7.3, "Ball-winning tenacity, shields back four efficiently", "Limited forward passing range", "Monitor"),
    ("Nikodem Borkowski", "Legia II Warszawa", 19, "LB", "Left", "vs ŁKS II Łódź (Away)", 7.5, "Calm in build-up, smart underlaps, strong stamina", "Aerial duels against tall wingers", "Shortlist"),
    ("Hubert Walczak", "Kotwica Kołobrzeg", 22, "ST", "Right", "vs Znicz Pruszków (Home)", 6.3, "Works hard pressing defenders, decent straight-line speed", "First touch under pressure, poor link-up passing", "Reject"),
    ("Konrad Rutkowski", "GKS Katowice", 21, "CB", "Left", "vs Motor Lublin (Home)", 8.0, "Rare left-footed ball-playing CB, aggressive front-foot defending", "Occasional rash fouls outside the box", "Sign"),
    ("Tymon Czarnecki", "Raków II", 18, "RWB", "Right", "vs Sandecja Nowy Sącz (Away)", 7.4, "Direct running, energetic counter-pressing, crisp cutbacks", "Defensive positioning in transition", "Monitor"),
    ("Maciej Sobczak", "Cracovia", 24, "CM", "Right", "vs Lech Poznań (Away)", 7.0, "Reliable tempo setter, disciplined tactical shape", "Slow acceleration, low box-crash threat", "Monitor"),
    ("Błażej Sawicki", "Podbeskidzie", 20, "LW", "Right", "vs Chrobry Głogów (Home)", 7.2, "Direct 1v1 runner, draws fouls on the flank", "Defensive work rate, erratic decision making", "Monitor"),
    ("Wiktor Kubiak", "Olimpia Grudziądz", 21, "GK", "Right", "vs Hutnik Kraków (Away)", 6.7, "Good agility on low shots, quick throws to start counters", "Decision making when rushing off the line", "Reject"),
    ("Alan Szczepański", "Polonia Bytom", 23, "ST", "Both", "vs KKS Kalisz (Away)", 7.6, "Intelligent pressing, clinical on cutbacks with both feet", "Limited hold-up play against physical CBs", "Shortlist"),
    ("Kacper Urbański", "Lechia Gdańsk", 19, "CM", "Right", "vs Arka Gdynia (Home)", 8.6, "Elite press resistance, creative vision, mature tempo control", "Aerial presence in own box", "Sign"),
    ("Cezary Tomaszewski", "Resovia Rzeszów", 27, "LB", "Left", "vs Stal Stalowa Wola (Home)", 5.9, "Decent set-piece delivery, vocal leader", "Heavy legs in final 20 minutes, beaten easily 1v1", "Reject"),
    ("Miłosz Brzeziński", "KKS Kalisz", 20, "CB", "Right", "vs Wisła Puławy (Home)", 7.3, "Aggressive anticipation, strong recovery sprints", "Long-ball distribution accuracy", "Monitor"),
    ("Nataniel Chmiel", "Śląsk II Wrocław", 18, "RW", "Left", "vs Rekord Bielsko-Biała (Away)", 7.7, "Sharp feints, dangerous inverted runs, crisp left-footed shooting", "Physical strength in shoulder-to-shoulder duels", "Shortlist"),
    ("Radosław Gajewski", "Pogoń Siedlce", 25, "CDM", "Right", "vs Górnik Łęczna (Home)", 6.4, "Strong tackler, breaks up central attacks", "Slow decision making, frequent backward passes", "Reject"),
    ("Eryk Kowalczyk", "Górnik Łęczna", 22, "CAM", "Left", "vs Wisła Płock (Away)", 7.5, "Clever pocket positioning, quick wall passes around the box", "Low defensive duel win rate", "Shortlist"),
    ("Fabian Marciniak", "Warta Poznań", 21, "RB", "Right", "vs Termalica (Home)", 7.8, "High overlapping intensity, accurate low crosses, solid 1v1", "Occasionally caught upfield during counters", "Shortlist"),
    ("Paweł Ostrowski", "Zagłębie Sosnowiec", 28, "CB", "Right", "vs Chojniczanka (Away)", 5.8, "Strong in static box defending", "Very poor mobility, loses track of runners in behind", "Reject"),
    ("Julian Sadowski", "Wisła Kraków", 19, "CM", "Left", "vs ŁKS Łódź (Home)", 8.0, "High passing accuracy, smart forward runs, presses intelligently", "Needs to add physical stamina for full 90 minutes", "Sign"),
    ("Olivier Baran", "Ruch Chorzów", 20, "LW", "Right", "vs GKS Tychy (Home)", 7.4, "Dynamic ball carrier, dangerous cutting onto right foot", "Final shot selection under pressure", "Monitor"),
    ("Artur Pietrzak", "Stal Stalowa Wola", 24, "ST", "Right", "vs Resovia (Away)", 6.6, "Strong aerial target, works hard for flick-ons", "Slow to turn, low pressing volume", "Monitor"),
    ("Antoni Kozłowski", "Lech Poznań", 17, "CAM", "Right", "vs Zagłębie Lubin (Home)", 8.4, "Exceptional spatial awareness, crisp through balls, calm finisher", "Upper-body strength in physical midfield battles", "Sign"),
    ("Damian Wróblewski", "Motor Lublin", 23, "LWB", "Left", "vs Korona Kielce (Away)", 7.1, "Good engine, disciplined defensive cover", "Inconsistent crossing accuracy on the run", "Monitor"),
    ("Krystian Malec", "Odra Opole", 22, "RB", "Right", "vs Miedź Legnica (Home)", 6.8, "Aggressive ball-winner, reliable short pass option", "Lacks burst of pace in final third", "Monitor"),
    ("Marcel Stasiak", "Jagiellonia II", 19, "ST", "Left", "vs Unia Skierniewice (Home)", 7.9, "Sharp off-the-shoulder runs, clinical left-footed finishes", "Link-up play with back to goal", "Shortlist"),
]

def create_table(conn):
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

def seed_database(reset: bool = False):
    with sqlite3.connect(DB_PATH) as conn:
        create_table(conn)
        if reset:
            conn.execute("DELETE FROM scout_reports")
        count = conn.execute("SELECT COUNT(*) FROM scout_reports").fetchone()[0]
        if count == 0:
            rows = [
                (
                    name, club, age, pos, foot, ctx, rating, strengths, weaknesses, rec,
                    f"Seeded scouting report for {name} ({age}, {foot}-footed {pos}, {club}). Match: {ctx}. Strengths: {strengths}. Weaknesses: {weaknesses}. Rating: {rating}/10. Recommendation: {rec}."
                )
                for (name, club, age, pos, foot, ctx, rating, strengths, weaknesses, rec) in SAMPLE_REPORTS
            ]
            conn.executemany("""
                INSERT INTO scout_reports (
                    player_name, club, age, position, preferred_foot,
                    match_context, rating, strengths, weaknesses, recommendation, raw_note
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, rows)
            conn.commit()
            return len(rows)
        return 0

if __name__ == "__main__":
    inserted = seed_database(reset=True)
    print(f"Database '{DB_PATH}' initialized and seeded with {inserted} scouting reports.")