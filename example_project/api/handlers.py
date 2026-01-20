"""
API request handlers.
"""

from utils.helpers import format_response
from utils.logger import log_info, log_error
from services.auth import AuthService


class UserHandler:
    """Handles user-related API requests."""
    
    def __init__(self, auth_service: AuthService):
        self.auth_service = auth_service
        log_info("UserHandler initialized")
    
    def handle_login(self, request_data):
        """Handle login request."""
        try:
            username = request_data.get("username")
            password = request_data.get("password")
            
            success = self.auth_service.login(username, password)
            
            if success:
                return format_response({"message": "Login successful"}, 200)
            else:
                return format_response({"message": "Invalid credentials"}, 401)
        
        except Exception as e:
            log_error(f"Login handler error: {e}")
            return format_response({"message": "Internal error"}, 500)
    
    def handle_logout(self, request_data):
        """Handle logout request."""
        try:
            session_id = request_data.get("session_id")
            self.auth_service.logout(session_id)
            return format_response({"message": "Logout successful"}, 200)
        
        except Exception as e:
            log_error(f"Logout handler error: {e}")
            return format_response({"message": "Internal error"}, 500)
