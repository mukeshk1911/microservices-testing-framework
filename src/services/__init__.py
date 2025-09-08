
<create_file path="/home/ubuntu/microservices-testing-framework/src/services/generate_aggregated_deals/__init__.py"/>

<create_file path="/home/ubuntu/microservices-testing-framework/src/services/generate_aggregated_deals/client.py">
"""
Client implementation for Generate Aggregated Deals service.
This module provides a specialized client for the service with additional business logic.
"""

from datetime import datetime
from typing import Dict, Any, Optional, Tuple
from ...framework.service_client import ServiceClient


class GenerateAggregatedDealsClient(ServiceClient):
    """Specialized client for Generate Aggregated Deals service."""
    
    def __init__(self, base_url: str, default_headers: Optional[Dict[str, str]] = None, 
                 timeout: int = 30, retry_attempts: int = 3):
        super().__init__(base_url, default_headers, timeout, retry_attempts)
        self.service_endpoint = "/api/v1/deals/generate-aggregated"
    
    def generate_aggregated_deals(self, manager_code: int, box_date: str, 
                                 user_name: str, user_email: str) -> Tuple[int, Dict[str, Any], float]:
        """
        Generate aggregated deals for the specified parameters.
        
        Args:
            manager_code: UV's manager code
            box_date: Date for processing (YYYY-MM-DD format)
            user_name: Username for email
            user_email: Email address
            
        Returns:
            Tuple of (status_code, response_data, response_time_seconds)
        """
        parameters = {
            "ManagerCode": manager_code,
            "BoxDate": box_date,
            "UserName": user_name,
            "UserEmail": user_email
        }
        
        return self.make_request(self.service_endpoint, "POST", parameters)
    
    def validate_manager_code(self, manager_code: int) -> bool:
        """Validate manager code according to business rules."""
        return 1000 <= manager_code <= 9999
    
    def validate_date_format(self, date_string: str) -> bool:
        """Validate date format."""
        try:
            datetime.strptime(date_string, "%Y-%m-%d")
            return True
        except ValueError:
            return False
    
    def validate_email_format(self, email: str) -> bool:
        """Basic email format validation."""
        import re
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return bool(re.match(pattern, email))
    
    def get_service_info(self) -> Dict[str, Any]:
        """Get information about the service."""
        return {
            "name": "Generate Aggregated Deals",
            "endpoint": self.service_endpoint,
            "method": "POST",
            "description": "Generates aggregated deals data for specified manager and date",
            "parameters": {
                "ManagerCode": {
                    "type": "int",
                    "required": True,
                    "description": "UV's manager code",
                    "constraints": "1000-9999"
                },
                "BoxDate": {
                    "type": "datetime",
                    "required": True,
                    "description": "Date for processing",
                    "format": "YYYY-MM-DD"
                },
                "UserName": {
                    "type": "string",
                    "required": True,
                    "description": "Username for email"
                },
                "UserEmail": {
                    "type": "string",
                    "required": True,
                    "description": "Email address"
                }
            }
        }
