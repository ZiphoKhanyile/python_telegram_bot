import http.client
import json
from config import My_Api
from datetime import datetime, timedelta

conn = http.client.HTTPSConnection("v3.football.api-sports.io")
headers = {'x-apisports-key': My_Api}

# Test with date range - look for any fixtures
print("=" * 60)
print("TEST: Premier League 2024 - ANY status - Date range")
print("=" * 60)

today = datetime.now()
start = (today - timedelta(days=30)).strftime("%Y-%m-%d")
end = (today + timedelta(days=90)).strftime("%Y-%m-%d")

print(f"Testing date range: {start} to {end}")

conn.request("GET", f"/fixtures?league=39&season=2024&from={start}&to={end}", headers=headers)
res = conn.getresponse()
data = json.loads(res.read().decode("utf-8"))
print(f"Results: {data['results']}")
print(f"Response count: {len(data['response'])}")
if data['errors']:
    print(f"Errors: {data['errors']}")
if data['response']:
    print("\nFirst 3 fixtures:")
    for i, fixture in enumerate(data['response'][:3]):
        print(f"\n{i+1}. {fixture['teams']['home']['name']} vs {fixture['teams']['away']['name']}")
        print(f"   Date: {fixture['fixture']['date']}")
        print(f"   Status: {fixture['fixture']['status']['short']}")

print("\n" + "=" * 60)
print("TEST 2: All leagues - All fixtures in 2024")
print("=" * 60)

conn.request("GET", f"/fixtures?season=2024&from={start}&to={end}", headers=headers)
res = conn.getresponse()
data = json.loads(res.read().decode("utf-8"))
print(f"Results: {data['results']}")
print(f"Response count: {len(data['response'])}")
if data['response']:
    print("\nFirst 5 fixtures from any league:")
    for i, fixture in enumerate(data['response'][:5]):
        print(f"{i+1}. {fixture['teams']['home']['name']} vs {fixture['teams']['away']['name']} ({fixture['league']['name']})")
