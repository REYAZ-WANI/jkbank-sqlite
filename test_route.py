from app import app

with app.test_client() as client:
    response = client.get('/')
    print(f"Status: {response.status_code}")
    print(f"Content length: {len(response.data)}")
    print(f"First 200 chars: {response.data[:200]}")
