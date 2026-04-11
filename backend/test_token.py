from src.services.auth import decode_token

token = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiI0MjczNDRiYy00ZTE2LTRmZDAtYjZjZS01NDhjMjVjMDNkZWUiLCJleHAiOjE3NzU4ODA0NDd9.bjJ14TRdjVltvHFfvHEKNlfCKJSfSGD2d1FtvKeCFa4"
payload = decode_token(token)
print(f"Payload: {payload}")
print(f"Payload type: {type(payload)}")
if payload:
    user_id = payload.get("sub")
    print(f"User ID: {user_id}")
