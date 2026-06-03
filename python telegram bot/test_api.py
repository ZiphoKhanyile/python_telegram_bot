import http.client
import json
from config import My_Api

# Test API function
def fetch_sports_api_data():
    """Fetch data from the sports football API"""
    try:
        conn = http.client.HTTPSConnection("v3.football.api-sports.io")
        headers = {
            'x-apisports-key': My_Api
        }
        
        conn.request("GET", "/fixtures/headtohead?h2h=33-34", headers=headers)
        res = conn.getresponse()
        data = res.read()
        
        api_data = json.loads(data.decode("utf-8"))
        print("✅ API Data Retrieved:")
        print(json.dumps(api_data, indent=2))
        return api_data
    
    except Exception as e:
        print(f"❌ Error fetching API data: {e}")

# Run the test
if __name__ == "__main__":
    print("Starting API test...")
    fetch_sports_api_data()
    print("Test complete!")
