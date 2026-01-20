"""
API route definitions.
"""

from api.handlers import UserHandler
from utils.logger import log_info


class Router:
    """API router."""
    
    def __init__(self, user_handler: UserHandler):
        self.user_handler = user_handler
        self.routes = self._setup_routes()
        log_info("Router initialized")
    
    def _setup_routes(self):
        """Setup route mappings."""
        return {
            "/api/login": self.user_handler.handle_login,
            "/api/logout": self.user_handler.handle_logout,
        }
    
    def route(self, path, request_data):
        """Route request to appropriate handler."""
        log_info(f"Routing request to: {path}")
        
        if path in self.routes:
            handler = self.routes[path]
            return handler(request_data)
        
        return {"error": "Not found", "status": 404}
