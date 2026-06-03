import requests
from datetime import date
from config import My_Api
from dotenv import load_dotenv
import os

def fetch_fixtures():
    today = date.today().strftime("%Y-%m-%d")

    url = "https://v3.football.api-sports.io/fixtures"
    headers = {'x-apisports-key': My_Api}

    response = requests.get(url, headers=headers, params={"date": today})

    if response.status_code != 200:
        print("API error:", response.status_code)
        return []

    data = response.json()

    if not data.get("response"):
        print("No matches today")
        return []

    return data["response"]







load_dotenv()
API_KEY = os.getenv("API_KEY")




def fetch_team_stats(team_id, league_id, season):
    url = "https://v3.football.api-sports.io/teams/statistics"
    headers = {"x-apisports-key": API_KEY}

    params = {
        "team": team_id,
        "league": league_id,
        "season": season
    }

    try:
        response = requests.get(url, headers=headers, params=params, timeout=10)
        data = response.json()

        result = data.get("response")
        if not result:
            {
           "form": "",
           "goals_for": 0,
           "goals_against": 0
         }

        # API sometimes returns dict, not list
        if isinstance(result, list):
            result = result[0]

        return {
            "form": result.get("form") or "",
            "goals_for": result.get("goals", {}).get("for", {}).get("total", {}).get("total") or 0,
            "goals_against": result.get("goals", {}).get("against", {}).get("total", {}).get("total") or 0
        }

    except Exception as e:
        print("❌ API fetch error:", e)
        return {
    "form": "",
    "goals_for": 0,
    "goals_against": 0
}



# adding odds fetching for better predictions

def fetch_odds(fixture_id):
    url = "https://v3.football.api-sports.io/odds"
    
    headers = {"x-apisports-key": API_KEY}
    
    params = {"fixture": fixture_id}

    response = requests.get(url, headers=headers, params=params)
    data = response.json()

    return data["response"]




def fetch_odds_by_date():
    today = date.today().strftime("%Y-%m-%d")

    url = "https://v3.football.api-sports.io/odds"
    headers = {"x-apisports-key": API_KEY}

    response = requests.get(url, headers=headers, params={"date": today})
    data = response.json()

    if response.status_code != 200:
     print("Odds API error:", response.status_code)
     return []

    data = response.json()
    return data.get("response", [])




def extract_odds(odds_data):
    try:
        bookmakers = odds_data[0]["bookmakers"]

        for bookmaker in bookmakers:
            for bet in bookmaker["bets"]:
                if bet["name"] == "Match Winner":
                    values = bet["values"]

                    home_odds = float(values[0]["odd"])
                    draw_odds = float(values[1]["odd"])
                    away_odds = float(values[2]["odd"])

                    return home_odds, draw_odds, away_odds

    except (KeyError, IndexError, TypeError):
        return None, None, None

    return None, None, None




def safe_team_stats(raw):
    """
    Converts API response into clean, predictable structure
    """

    if not raw:
        return None

    try:
        return {
            "form": raw.get("form") or "",
            "goals_for": int(raw.get("goals", {}).get("for", {}).get("total", {}).get("total") or 0),
            "goals_against": int(raw.get("goals", {}).get("against", {}).get("total", {}).get("total") or 0)
        }
    except Exception as e:
        print("❌ API parsing failed:", e)
        return None