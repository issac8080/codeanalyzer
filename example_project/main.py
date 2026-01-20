"""
Main application entry point.
"""

from services.database import Database
from services.auth import AuthService
from api.handlers import UserHandler
from api.routes import Router
from utils.logger import log_info


def create_app():
    """Create and configure the application."""
    log_info("Starting application...")
    
    # Initialize services
    db = Database("postgresql://localhost:5432/mydb")
    auth_service = AuthService(db)
    
    # Initialize API layer
    user_handler = UserHandler(auth_service)
    router = Router(user_handler)
    
    log_info("Application started successfully")
    
    return router


def main():
    """Main entry point."""
    app = create_app()
    
    # Simulate some requests
    response = app.route("/api/login", {
        "username": "admin",
        "password": "secret123"
    })
    
    print(f"Response: {response}")


if __name__ == "__main__":
    main()
