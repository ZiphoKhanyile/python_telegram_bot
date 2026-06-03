import psycopg2
import os
from dotenv import load_dotenv, find_dotenv


load_dotenv(find_dotenv())

DATABASE_URL = os.getenv("DATABASE_URL")
if not DATABASE_URL:
    raise RuntimeError(
        "DATABASE_URL is missing. Add DATABASE_URL to your .env file or set it in the environment."
    )

def get_connection():
    return psycopg2.connect(DATABASE_URL, sslmode="require")


def save_fixture(conn, match):
    
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO fixtures (fixture_id, date, home_team, away_team, league)
        VALUES (%s, %s, %s, %s, %s)
        ON CONFLICT (fixture_id) DO NOTHING
    """, (
        match["fixture"]["id"],
        match["fixture"]["date"],
        match["teams"]["home"]["name"],
        match["teams"]["away"]["name"],
        match["league"]["name"]
    ))

    conn.commit()
    cursor.close()
    



# save team stats 
def save_team_stats(conn, team_id, league_id, season, stats):
    cursor = conn.cursor()

    try:
        form = stats.get("form", "")

        # 🔥 handle both formats safely
        if "goals_for" in stats:
            goals_for = stats.get("goals_for", 0)
            goals_against = stats.get("goals_against", 0)
        else:
            goals_for = stats.get("goals", {}).get("for", {}).get("total", {}).get("total", 0)
            goals_against = stats.get("goals", {}).get("against", {}).get("total", {}).get("total", 0)

    except Exception as e:
        print(f"⚠️ Stats error for team {team_id}: {e}")
        cursor.close()
        return

    cursor.execute("""
        INSERT INTO team_stats (team_id, league_id, season, form, goals_for, goals_against, last_updated)
        VALUES (%s, %s, %s, %s, %s, %s, CURRENT_DATE)
        ON CONFLICT (team_id, league_id, season) DO UPDATE
        SET 
            form = EXCLUDED.form,
            goals_for = EXCLUDED.goals_for,
            goals_against = EXCLUDED.goals_against,
            last_updated = CURRENT_DATE;
    """, (team_id, league_id, season, form, goals_for, goals_against))

    conn.commit()
    cursor.close()  



# geting team stats from my supabase database to use on my prediction model
def get_team_stats(conn, team_id, league_id, season):
    
    cursor = conn.cursor()

    cursor.execute("""
        SELECT form, goals_for, goals_against
        FROM team_stats
        WHERE team_id = %s AND league_id = %s AND season = %s
    """, (team_id, league_id, season))

    result = cursor.fetchone()

    cursor.close()
    

    if not result:
     return {
        "form": "",
        "goals_for": 0,
        "goals_against": 0
    }

    
    return {
    "form": result[0] or "",
    "goals_for": result[1] or 0,
    "goals_against": result[2] or 0
    }





def save_prediction(conn, fixture_id, winner, confidence):
    cursor = conn.cursor()

    cursor.execute("""
    INSERT INTO predictions (fixture_id, predicted_winner, confidence)
    VALUES (%s, %s, %s)
    ON CONFLICT (fixture_id) DO UPDATE
    SET 
        predicted_winner = EXCLUDED.predicted_winner,
        confidence = EXCLUDED.confidence
    """, (fixture_id, winner, confidence))

    conn.commit()
    cursor.close()


def get_top_predictions(conn):
    
    cursor = conn.cursor()

    cursor.execute("""
        SELECT f.home_team, f.away_team, p.predicted_winner, p.confidence, p.odds, p.value
        FROM predictions p
        JOIN fixtures f ON p.fixture_id = f.fixture_id
        ORDER BY p.confidence DESC
        LIMIT 15
    """)

    results = cursor.fetchall()
    cursor.close()
    

    return results







def already_predicted(conn, fixture_id):
    
    cursor = conn.cursor()

    cursor.execute("""
        SELECT COUNT(*) FROM predictions WHERE fixture_id = %s
    """, (fixture_id,))

    count = cursor.fetchone()[0]
    cursor.close()
    

    return count > 0






#saving odd and getting them for main pipeline to compare with the model confidence and find value bets



def save_odds(conn, fixture_id, home, draw, away):
    
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO odds (fixture_id, home_odds, draw_odds, away_odds)
        VALUES (%s, %s, %s, %s)
        ON CONFLICT (fixture_id) DO UPDATE
        SET 
            home_odds = EXCLUDED.home_odds,
            draw_odds = EXCLUDED.draw_odds,
            away_odds = EXCLUDED.away_odds,
            updated_at = CURRENT_TIMESTAMP;
    """, (fixture_id, home, draw, away))

    conn.commit()
    cursor.close()
    




def get_odds(conn, fixture_id):
    cursor = conn.cursor()

    cursor.execute("""
        SELECT home_odds, draw_odds, away_odds
        FROM odds
        WHERE fixture_id = %s
    """, (fixture_id,))

    result = cursor.fetchone()
    cursor.close()

    if not result:
        return None

    home, draw, away = result

    # CLEAN NULL VALUES
    if home is None or away is None:
        return None

    return float(home), float(draw or 0), float(away)




def odds_exist_today(conn):
   
    cursor = conn.cursor()

    cursor.execute("""
        SELECT COUNT(*) FROM odds
        WHERE DATE(updated_at) = CURRENT_DATE
    """)

    count = cursor.fetchone()[0]

    cursor.close()
   

    return count > 0





    