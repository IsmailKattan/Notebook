"""
Test Flask chatbot health endpoint.
Make sure Flask app is running, then run: python test_flask_ollama.py
Or test manually: curl http://localhost:5000/api/chatbot/health
"""
import requests
import sys

def test_flask_chatbot_health():
    """Test Flask chatbot health endpoint"""
    flask_url = "http://localhost:5000"
    
    print("=" * 50)
    print("Testing Flask Chatbot Health Endpoint")
    print("=" * 50)
    print("\nNote: Make sure Flask app is running first!")
    print("Start Flask with: flask run  or  python app.py\n")
    
    try:
        # Note: This requires authentication, so it might fail
        # In a real scenario, you'd need to login first
        response = requests.get(f"{flask_url}/api/chatbot/health", timeout=5)
        
        if response.status_code == 200:
            data = response.json()
            print("[OK] Health check successful!")
            print(f"Status: {data.get('status')}")
            print(f"Ollama Running: {data.get('ollama_running')}")
            print(f"Model Available: {data.get('model_available')}")
            print(f"Model Name: {data.get('model_name')}")
        elif response.status_code == 401:
            print("[INFO] Endpoint requires authentication")
            print("You need to login first, or test from the browser")
            print(f"Visit: {flask_url}/api/chatbot/health (after logging in)")
        else:
            print(f"[ERROR] Status code: {response.status_code}")
            print(f"Response: {response.text}")
            
    except requests.exceptions.ConnectionError:
        print(f"[ERROR] Cannot connect to Flask at {flask_url}")
        print("Make sure Flask app is running!")
        return False
    except Exception as e:
        print(f"[ERROR] Error: {e}")
        return False
    
    print("\n" + "=" * 50)
    return True

if __name__ == "__main__":
    test_flask_chatbot_health()

