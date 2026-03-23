import logging

logger = logging.getLogger(__name__)

class UserActivityLoggerMiddleware:
    
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        
        if hasattr(request, 'user') and request.user.is_authenticated:
            
            log_message = f"[User Activity] User: {request.user.username} | Method: {request.method} | Path: {request.path}"
            print(log_message)
            logger.info(log_message)

        response = self.get_response(request)
        
        return response
