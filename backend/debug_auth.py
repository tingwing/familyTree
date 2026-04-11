from src.api.middleware.auth import get_current_user
from fastapi.security import HTTPAuthorizationCredentials
from jose import jwt
from fastapi import Request, Depends

# 创建假请求和凭据
class FakeRequest:
    def __init__(self):
        pass

credentials = HTTPAuthorizationCredentials(scheme="Bearer", credentials="eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIyNzE2N2ZlZC03ZTllLTQ1ZDAtYjFlMy03ODdjNmZlNTE3ZTMiLCJleHAiOjE3NzU4ODMwOTZ9.aesno2ls8W6UbE83X3Lc_l6vYDwgpQchcHLB1jsE3JQ")

print("Testing get_current_user function...")
print(f"Credentials: {credentials}")

try:
    user = get_current_user(None, credentials)
    print(f"User found: {user}")
    if user:
        print(f"User ID: {user.id}")
        print(f"User email: {user.email}")
except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()
