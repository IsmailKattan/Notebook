"""
Test script to check if Ollama is working from Flask environment.
Run this script: python test_ollama.py
"""
import requests
import os

def test_ollama_connection():
    """Test if Ollama API is accessible"""
    ollama_url = os.getenv('OLLAMA_BASE_URL', 'http://localhost:11434')
    
    print("=" * 50)
    print("Testing Ollama Connection")
    print("=" * 50)
    
    # Test 1: Check if Ollama is running
    print("\n1. Checking if Ollama is running...")
    try:
        response = requests.get(f"{ollama_url}/api/tags", timeout=5)
        if response.status_code == 200:
            print("   [OK] Ollama is running!")
            models = response.json().get('models', [])
            print(f"   [OK] Found {len(models)} model(s)")
            for model in models:
                print(f"     - {model.get('name', 'Unknown')}")
        else:
            print(f"   [ERROR] Ollama returned status code: {response.status_code}")
            return False
    except requests.exceptions.ConnectionError:
        print(f"   [ERROR] Cannot connect to Ollama at {ollama_url}")
        print("   Make sure Ollama is running!")
        return False
    except Exception as e:
        print(f"   [ERROR] Error: {e}")
        return False
    
    # Test 2: Check if Gemma 2:9b is available
    print("\n2. Checking if Gemma 2:9b model is available...")
    model_name = os.getenv('CHATBOT_MODEL', 'gemma2:9b')
    model_names = [model.get('name', '') for model in models]
    is_available = any(model_name in name for name in model_names)
    
    if is_available:
        print(f"   [OK] {model_name} is available!")
    else:
        print(f"   [ERROR] {model_name} is NOT available")
        print(f"   Available models: {', '.join(model_names)}")
        return False
    
    # Test 3: Test a simple generation
    print("\n3. Testing model generation...")
    try:
        test_prompt = "Say 'Hello, Ollama is working!' in one sentence."
        response = requests.post(
            f"{ollama_url}/api/generate",
            json={
                "model": model_name,
                "prompt": test_prompt,
                "stream": False
            },
            timeout=30
        )
        
        if response.status_code == 200:
            result = response.json()
            generated_text = result.get('response', '')
            print(f"   [OK] Model generated response successfully!")
            print(f"   Response: {generated_text[:100]}...")
        else:
            print(f"   [ERROR] Generation failed with status: {response.status_code}")
            return False
    except Exception as e:
        print(f"   [ERROR] Error during generation: {e}")
        return False
    
    print("\n" + "=" * 50)
    print("[SUCCESS] All tests passed! Ollama is working correctly.")
    print("=" * 50)
    return True

if __name__ == "__main__":
    test_ollama_connection()

