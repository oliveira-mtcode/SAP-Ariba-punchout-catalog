"""
Logging service for comprehensive error capture and logging
"""
import logging
import structlog
from typing import Dict, Any, Optional
from datetime import datetime
import json
from pathlib import Path

from config import settings


class LoggingService:
    """Service for comprehensive logging and error capture"""
    
    def __init__(self):
        self.setup_logging()
        self.logger = structlog.get_logger()
    
    def setup_logging(self):
        """Setup structured logging"""
        # Configure structlog
        structlog.configure(
            processors=[
                structlog.stdlib.filter_by_level,
                structlog.stdlib.add_logger_name,
                structlog.stdlib.add_log_level,
                structlog.stdlib.PositionalArgumentsFormatter(),
                structlog.processors.TimeStamper(fmt="iso"),
                structlog.processors.StackInfoRenderer(),
                structlog.processors.format_exc_info,
                structlog.processors.UnicodeDecoder(),
                structlog.processors.JSONRenderer()
            ],
            context_class=dict,
            logger_factory=structlog.stdlib.LoggerFactory(),
            wrapper_class=structlog.stdlib.BoundLogger,
            cache_logger_on_first_use=True,
        )
        
        # Setup file logging
        log_dir = Path("logs")
        log_dir.mkdir(exist_ok=True)
        
        # Configure file handlers
        file_handler = logging.FileHandler(
            log_dir / "punchout_catalog.log",
            encoding='utf-8'
        )
        file_handler.setLevel(logging.INFO)
        
        error_handler = logging.FileHandler(
            log_dir / "errors.log",
            encoding='utf-8'
        )
        error_handler.setLevel(logging.ERROR)
        
        # Configure formatters
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        file_handler.setFormatter(formatter)
        error_handler.setFormatter(formatter)
        
        # Setup root logger
        root_logger = logging.getLogger()
        root_logger.setLevel(getattr(logging, settings.log_level.upper()))
        root_logger.addHandler(file_handler)
        root_logger.addHandler(error_handler)
        
        # Console handler for development
        if settings.debug:
            console_handler = logging.StreamHandler()
            console_handler.setLevel(logging.DEBUG)
            console_formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
            )
            console_handler.setFormatter(console_formatter)
            root_logger.addHandler(console_handler)
    
    def log_cxml_message(self, message_type: str, direction: str, 
                        content: str, session_id: Optional[str] = None,
                        additional_data: Optional[Dict[str, Any]] = None):
        """Log cXML message exchange"""
        log_data = {
            "message_type": message_type,
            "direction": direction,  # "inbound" or "outbound"
            "content": content,
            "session_id": session_id,
            "timestamp": datetime.now().isoformat(),
            "additional_data": additional_data or {}
        }
        
        self.logger.info(
            "cXML message exchange",
            **log_data
        )
    
    def log_punchout_setup_request(self, request_data: Dict[str, Any], 
                                  session_id: str):
        """Log PunchoutSetupRequest"""
        self.logger.info(
            "PunchoutSetupRequest received",
            session_id=session_id,
            buyer_cookie=request_data.get('buyer_cookie'),
            operation=request_data.get('operation'),
            user_identity=request_data.get('user_identity')
        )
    
    def log_punchout_setup_response(self, response_data: Dict[str, Any], 
                                   session_id: str):
        """Log PunchoutSetupResponse"""
        self.logger.info(
            "PunchoutSetupResponse sent",
            session_id=session_id,
            status=response_data.get('status'),
            start_page_url=response_data.get('start_page_url')
        )
    
    def log_order_message(self, order_data: Dict[str, Any], session_id: str):
        """Log OrderMessage"""
        self.logger.info(
            "OrderMessage sent",
            session_id=session_id,
            order_id=order_data.get('order_id'),
            total_amount=order_data.get('total_amount'),
            item_count=len(order_data.get('items', []))
        )
    
    def log_error(self, error_type: str, error_message: str, 
                  session_id: Optional[str] = None,
                  additional_context: Optional[Dict[str, Any]] = None):
        """Log error with context"""
        self.logger.error(
            "Error occurred",
            error_type=error_type,
            error_message=error_message,
            session_id=session_id,
            timestamp=datetime.now().isoformat(),
            additional_context=additional_context or {}
        )
    
    def log_security_event(self, event_type: str, details: Dict[str, Any]):
        """Log security-related events"""
        self.logger.warning(
            "Security event",
            event_type=event_type,
            details=details,
            timestamp=datetime.now().isoformat()
        )
    
    def log_performance_metric(self, operation: str, duration_ms: float, 
                             additional_data: Optional[Dict[str, Any]] = None):
        """Log performance metrics"""
        self.logger.info(
            "Performance metric",
            operation=operation,
            duration_ms=duration_ms,
            timestamp=datetime.now().isoformat(),
            additional_data=additional_data or {}
        )
    
    def log_cart_operation(self, operation: str, session_id: str, 
                          product_id: Optional[str] = None,
                          quantity: Optional[int] = None):
        """Log cart operations"""
        self.logger.info(
            "Cart operation",
            operation=operation,
            session_id=session_id,
            product_id=product_id,
            quantity=quantity,
            timestamp=datetime.now().isoformat()
        )
    
    def log_authentication_attempt(self, username: str, success: bool, 
                                 ip_address: Optional[str] = None):
        """Log authentication attempts"""
        self.logger.info(
            "Authentication attempt",
            username=username,
            success=success,
            ip_address=ip_address,
            timestamp=datetime.now().isoformat()
        )
    
    def log_ariba_communication(self, endpoint: str, method: str, 
                               status_code: int, response_time_ms: float):
        """Log Ariba communication"""
        self.logger.info(
            "Ariba communication",
            endpoint=endpoint,
            method=method,
            status_code=status_code,
            response_time_ms=response_time_ms,
            timestamp=datetime.now().isoformat()
        )
    
    def get_log_summary(self, hours: int = 24) -> Dict[str, Any]:
        """Get log summary for the last N hours"""
        # This would typically query a log aggregation system
        # For now, return a placeholder
        return {
            "total_messages": 0,
            "error_count": 0,
            "success_rate": 100.0,
            "time_range": f"last_{hours}_hours"
        }



