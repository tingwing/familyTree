from src.models.user import User
from src.services.auth import verify_password
from src.db.connection import get_db_session

try:
    with get_db_session() as db:
        # Find user by email
        user = db.query(User).filter_by(email='newuser@example.com').first()
        
        if not user:
            print("User not found")
        else:
            print(f"User found: {user.username}")
            print(f"User password hash: {user.password_hash}")
            
            # Test password verification
            result = verify_password('test12345', user.password_hash)
            print(f"Password verification result: {result}")
except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()
