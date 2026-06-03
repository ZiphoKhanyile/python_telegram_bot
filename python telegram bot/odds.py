
from api import fetch_odds_by_date
from database import save_odds



# storing daily odds to avoid hitting API limits and also to have a historical record of odds for future analysis and model improvement

def store_daily_odds():
    odds_list = fetch_odds_by_date()

    for item in odds_list:
        try:
            fixture_id = item["fixture"]["id"]
            bookmakers = item["bookmakers"]

            for bookmaker in bookmakers:
                for bet in bookmaker["bets"]:
                    if bet["name"] == "Match Winner":
                        values = bet["values"]

                        home_odds = float(values[0]["odd"])
                        draw_odds = float(values[1]["odd"])
                        away_odds = float(values[2]["odd"])

                        save_odds(fixture_id, home_odds, draw_odds, away_odds)
                        break

        except (KeyError, IndexError, TypeError):
         continue
