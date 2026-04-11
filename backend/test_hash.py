from src.services.auth import hash_password

test_password = "test12345"
print(f"Testing password: '{test_password}'")
print(f"Password length: {len(test_password)} bytes")

try:
    hashed = hash_password(test_password)
    print(f"Successfully hashed: {hashed}")
except Exception as e:
    print(f"Error: {e}")
