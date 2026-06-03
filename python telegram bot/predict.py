from database import get_team_stats, save_team_stats
from api import fetch_team_stats
import math





def form_to_score(form):
    if not form:
        return 0.5  # neutral default

    score = 0
    for c in form:
        if c == "W":
            score += 3
        elif c == "D":
            score += 1

    return score / (len(form) * 3)











def get_or_fetch(conn, team_id, league_id, season):

    # 1. CHECK DB FIRST
    stats = get_team_stats(conn, team_id, league_id, season)
    if stats:
        return stats

    # 2. FETCH FROM API
    api_stats = fetch_team_stats(team_id, league_id, season)

    # 3. HARD SAFETY CHECK
    if not api_stats or not isinstance(api_stats, dict):
        return {
    "form": "",
    "goals_for": 0,
    "goals_against": 0
}

    # 4. CLEAN DATA (NEVER TRUST RAW API)
    cleaned = {
        "form": api_stats.get("form") or "",
        "goals_for": int(api_stats.get("goals_for") or 0),
        "goals_against": int(api_stats.get("goals_against") or 0)
    }

    # 5. SAVE CLEAN DATA ONLY
    save_team_stats(conn, team_id, league_id, season, cleaned)

    return cleaned






def predict_over_1_5(home_stats, away_stats):
    home_gf = float(home_stats.get("goals_for") or 0)
    home_ga = float(home_stats.get("goals_against") or 0)

    away_gf = float(away_stats.get("goals_for") or 0)
    away_ga = float(away_stats.get("goals_against") or 0)

    score_potential = (
        (home_gf + away_gf) * 0.6 +
        (home_ga + away_ga) * 0.4
    )

    confidence = min(85, max(50, score_potential))

    if confidence < 60:
        return {
            "pick": None,
            "confidence": None,
            "reason": "Low scoring trend"
        }

    return {
        "pick": "Over 1.5 Goals",
        "confidence": round(confidence, 1),
        "reason": "Strong attacking or weak defensive data"
    }






def predict_match(conn, match):
    home_id = match["teams"]["home"]["id"]
    away_id = match["teams"]["away"]["id"]
    league_id = match["league"]["id"]
    season = match["league"]["season"]

    home_name = match["teams"]["home"]["name"]
    away_name = match["teams"]["away"]["name"]

    home_stats = get_or_fetch(conn, home_id, league_id, season)
    away_stats = get_or_fetch(conn, away_id, league_id, season)

    if not home_stats or not away_stats:
        return None

    home_form = home_stats.get("form") or ""
    away_form = away_stats.get("form") or ""

    home_gf = float(home_stats.get("goals_for") or 0)
    home_ga = float(home_stats.get("goals_against") or 0)

    away_gf = float(away_stats.get("goals_for") or 0)
    away_ga = float(away_stats.get("goals_against") or 0)

    try:
        # ---------------- SCORING ---------------- #
        home_ratio = home_gf / (home_ga + 1)
        away_ratio = away_gf / (away_ga + 1)

        home_score = (
            form_to_score(home_form) * 0.4 +
            home_ratio * 0.3 +
            0.25  # reduced home advantage (was too strong)
        )

        away_score = (
            form_to_score(away_form) * 0.4 +
            away_ratio * 0.3
        )

        total = home_score + away_score
        if total == 0:
            return None

    except Exception as e:
        print("⚠️ scoring error:", e)
        return None

    # ---------------- CONFIDENCE (IMPROVED) ---------------- #
    diff = abs(home_score - away_score)
    confidence = 50 + (diff / total) * 50
    confidence = round(confidence, 1)

    # ---------------- DECISION ---------------- #
    if diff < 0.05:
        winner = "Draw"
        confidence = 50.0
    elif home_score > away_score:
        winner = home_name
    else:
        winner = away_name

    # ---------------- REASONS (SMART + CONDITIONAL) ---------------- #
    reasons = []

    # FORM
    home_wins = home_form.count("W")
    away_wins = away_form.count("W")

    if abs(home_wins - away_wins) >= 2:
        if home_wins > away_wins:
            reasons.append(f"Better form ({home_wins}W vs {away_wins}W)")
        else:
            reasons.append(f"Better form ({away_wins}W vs {home_wins}W)")

    # GOAL EFFICIENCY
    if abs(home_ratio - away_ratio) > 0.5:
        if home_ratio > away_ratio:
            reasons.append("Stronger attack/defense balance")
        else:
            reasons.append("Stronger attack/defense balance")

    # DEFENSE
    if abs(home_ga - away_ga) >= 3:
        if home_ga < away_ga:
            reasons.append("Stronger defense")
        else:
            reasons.append("Stronger defense")

    # HOME ADVANTAGE (only if meaningful)
    if winner == home_name and diff > 0.1:
        reasons.append("Home advantage")

    # CLEAN OUTPUT
    reasons = reasons[:3]

    if not reasons:
        reasons.append("Balanced matchup")

    over_market = predict_over_1_5(home_stats, away_stats)

    return {
        "home": home_name,
        "away": away_name,
        "winner": winner,
        "confidence": confidence,
        "reasons": reasons,
        "over_1_5": over_market
    }


# adding value bet calculation to my prediction model comparing the model confidence with the implied probability from the odds to find value bets

def evaluate_bet(confidence, odds):
    model_prob = confidence / 100
    implied_prob = 1 / odds

    value = model_prob * odds

    return model_prob, implied_prob, value




def is_value_bet(confidence, odds):
    if confidence is None or odds is None or odds == 0:
        return False, 0

    model_prob = confidence / 100
    value = model_prob * odds

    if value > 1.05 and confidence >= 70:
        return True, value
    return False, value