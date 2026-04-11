from src.models.user import User
from src.db.connection import get_db_session

try:
    with get_db_session() as db:
        user = User(
            email='directtest@example.com',
            username='directtest',
            password_hash='testhash123',
            first_name='Direct',
            last_name='Test'
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        print(f"User created successfully: {user.id}")
except Exception as e:
    print(f"Error creating user: {e}")
