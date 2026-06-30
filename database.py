import sqlite3

DB_NAME = "earnings.db"

def init_db():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()

    c.execute('''
        CREATE TABLE IF NOT EXISTS companies (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ticker TEXT UNIQUE NOT NULL,
            company_name TEXT,
            exchange TEXT,
            sector TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    c.execute('''
        CREATE TABLE IF NOT EXISTS transcripts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            company_id INTEGER,
            quarter TEXT,
            year INTEGER,
            transcript_text TEXT,
            source TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (company_id) REFERENCES companies(id)
        )
    ''')

    c.execute('''
        CREATE TABLE IF NOT EXISTS financial_signals (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            transcript_id INTEGER,
            revenue_mentioned TEXT,
            margin_commentary TEXT,
            guidance_numbers TEXT,
            yoy_growth TEXT,
            key_metrics TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (transcript_id) REFERENCES transcripts(id)
        )
    ''')

    c.execute('''
        CREATE TABLE IF NOT EXISTS tone_analysis (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            transcript_id INTEGER,
            overall_tone TEXT,
            confidence_score INTEGER,
            risk_language TEXT,
            positive_signals TEXT,
            negative_signals TEXT,
            tone_vs_prior TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (transcript_id) REFERENCES transcripts(id)
        )
    ''')

    c.execute('''
        CREATE TABLE IF NOT EXISTS guidance (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            transcript_id INTEGER,
            committed_targets TEXT,
            hedged_language TEXT,
            risk_factors TEXT,
            analyst_questions TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (transcript_id) REFERENCES transcripts(id)
        )
    ''')

    conn.commit()
    conn.close()
    print("Database initialised successfully")

if __name__ == "__main__":
    init_db()