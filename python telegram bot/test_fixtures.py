import http.client
import json
from datetime import datetime, timedelta
from config import My_Api

def fetch_fixtures() -> str:
    """Fetch fixtures from England Premier League and South African PSL"""
    try:
        conn = http.client.HTTPSConnection("v3.football.api-sports.io")
        headers = {'x-apisports-key': My_Api}
        
        # Fetch Premier League fixtures for current round
        conn.request("GET", "/fixtures?league=39&season=2024&round=Regular%20Season-32", headers=headers)
        res = conn.getresponse()
        pl_data = json.loads(res.read().decode("utf-8"))
        
        # Fetch PSL fixtures
        conn.request("GET", "/fixtures?league=237&season=2024&round=1", headers=headers)
        res = conn.getresponse()
        psl_data = json.loads(res.read().decode("utf-8"))
        
        # Format Premier League fixtures
        message = "⚽ **UPCOMING FIXTURES** ⚽\n\n"
        message += "🏴󠁧󠁢󠁥󠁮󠁧󠁿 **ENGLAND PREMIER LEAGUE**\n"
        message += "=" * 50 + "\n\n"
        
        if pl_data['response']:
            for fixture in pl_data['response'][:5]:
                home_team = fixture['teams']['home']['name']
                away_team = fixture['teams']['away']['name']
                match_time = datetime.fromisoformat(fixture['fixture']['date'].replace('Z', '+00:00'))
                formatted_time = match_time.strftime("%a, %d %b %H:%M")
                status = fixture['fixture']['status']['short']
                
                message += f"🕐 {formatted_time} [{status}]\n"
                message += f"  {home_team} vs {away_team}\n"
                if fixture['goals']['home'] is not None:
                    message += f"  Score: {fixture['goals']['home']} - {fixture['goals']['away']}\n"
                message += "\n"
        else:
            message += "No fixtures found.\n\n"
        
        # Format PSL fixtures
        message += "🏴 **SOUTH AFRICAN PSL**\n"
        message += "=" * 50 + "\n\n"
        
        if psl_data['response']:
            for fixture in psl_data['response'][:5]:
                home_team = fixture['teams']['home']['name']
                away_team = fixture['teams']['away']['name']
                match_time = datetime.fromisoformat(fixture['fixture']['date'].replace('Z', '+00:00'))
                formatted_time = match_time.strftime("%a, %d %b %H:%M")
                status = fixture['fixture']['status']['short']
                
                message += f"🕐 {formatted_time} [{status}]\n"
                message += f"  {home_team} vs {away_team}\n"
                if fixture['goals']['home'] is not None:
                    message += f"  Score: {fixture['goals']['home']} - {fixture['goals']['away']}\n"
                message += "\n"
        else:
            message += "No fixtures found.\n\n"
        
        message += "💡 *Odds feature coming soon!*"
        return message
    
    except Exception as e:
        return f"❌ Error fetching fixtures: {str(e)}"

if __name__ == "__main__":
    print(fetch_fixtures())
