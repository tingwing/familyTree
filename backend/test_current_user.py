from src.api.middleware.auth import get_current_user
from fastapi import Request, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

security = HTTPBearer(auto_error=False)

# Test with real token
token = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiI0MjczNDRiYy00ZTE2LTRmZDAtYjZjZS01NDhjMjVjMDNkZWUiLCJleHAiOjE3NzU4ODA0NDd9.bjJ14TRdjVltvHFfvHEKNlfCKJSfSGD2d1FtvKeCFa4"
credentials = HTTPAuthorizationCredentials(scheme="Bearer", credentials=token)

print(f"Credentials: {credentials}")
print(f"Token: {credentials.credentials}")

# Test the function
try:
    user = get_current_user(None, credentials)
    print(f"User: {user}")
except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()
