import http.client
import json
from config import My_Api

conn = http.client.HTTPSConnection("v3.football.api-sports.io")
headers = {'x-apisports-key': My_Api}

# Test different round formats
print("Testing different round formats for Premier League:")
print("=" * 50)

rounds_to_test = ["32", "Regular Season-32", "1", "Regular%20Season-1"]

for round_test in rounds_to_test:
    print(f"\nTrying round: {round_test}")
    conn.request("GET", f"/fixtures?league=39&season=2024&round={round_test}", headers=headers)
    res = conn.getresponse()
    data = json.loads(res.read().decode("utf-8"))
    print(f"Results: {data['results']}")
    if data['errors']:
        print(f"Errors: {data['errors']}")
    if data['response']:
        print(f"Found {len(data['response'])} fixtures")

