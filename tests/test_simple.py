import requests
import json

BASE_URL = "http://localhost:8000"

def test_health():
    try:
        response = requests.get(f"{BASE_URL}/health")
        print(f"✅ Health: {response.json()}")
        return True
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def test_risk():
    payload = {"user_id": 123, "repayment_ratio": 0.85, "total_transactions": 15}
    response = requests.post(f"{BASE_URL}/predict/risk", json=payload)
    print(f"✅ Risk: {response.json()}")
    return True

def test_recs():
    # Fix: Send user_id as JSON body instead of query parameter
    payload = {"user_id": 123, "num_recommendations": 3}
    response = requests.post(f"{BASE_URL}/recommend", json=payload)
    print(f"✅ Recommendations: {response.json()}")
    return True

if __name__ == "__main__":
    print("Testing API...")
    test_health()
    test_risk()
    test_recs()
    print("Done!")
