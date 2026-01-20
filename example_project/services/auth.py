"""
Authentication service.
"""

from utils.helpers import calculate_hash, validate_input
from utils.logger import log_info, log_warning
from services.database import Database


class AuthService:
    """Handles user authentication."""
    
    def __init__(self, db: Database):
        self.db = db
        log_info("AuthService initialized")
    
    def login(self, username, password):
        """Authenticate user."""
        validate_input(
            {"username": username, "password": password},
            ["username", "password"]
        )
        
        password_hash = calculate_hash(password)
        log_info(f"Login attempt for user: {username}")
        
        # Simulate database query
        user = self.db.query(f"SELECT * FROM users WHERE username='{username}'")
        return user is not None
    
    def logout(self, session_id):
        """Logout user."""
        log_info(f"Logout session: {session_id}")
        return True
    
    def validate_token(self, token):
        """Validate authentication token."""
        if not token:
            log_warning("Empty token provided")
            return False
        
        token_hash = calculate_hash(token)
        log_info(f"Validating token: {token_hash[:8]}...")
        return True
