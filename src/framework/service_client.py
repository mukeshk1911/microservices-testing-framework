import requests
import json
from typing import Dict, Any, Optional, Tuple
from datetime import datetime


class ServiceClient:
    """HTTP client for making requests to microservices."""
    
    def __init__(self, base_url: str, default_headers: Optional[Dict[str, str]] = None, 
                 timeout: int = 30, retry_attempts: int = 3):
        self.base_url = base_url.rstrip('/')
        self.default_headers = default_headers or {}
        self.timeout = timeout
        self.retry_attempts = retry_attempts
        self.session = requests.Session()
        self.session.headers.update(self.default_headers)
    
    def make_request(self, endpoint: str, method: str = "GET", 
                    parameters: Optional[Dict[str, Any]] = None,
                    headers: Optional[Dict[str, str]] = None) -> Tuple[int, Dict[str, Any], float]:
        """
        Make HTTP request to service endpoint.
        
        Args:
            endpoint: API endpoint path
            method: HTTP method (GET, POST, PUT, DELETE)
            parameters: Request parameters/body
            headers: Additional headers for this request
            
        Returns:
            Tuple of (status_code, response_data, response_time_seconds)
        """
        url = f"{self.base_url}{endpoint}"
        request_headers = {**self.default_headers}
        if headers:
            request_headers.update(headers)
        
        request_data = self._prepare_request_data(parameters)
        
        start_time = datetime.now()
        
        for attempt in range(self.retry_attempts):
            try:
                if method.upper() == "GET":
                    response = self.session.get(url, params=request_data, 
                                              headers=request_headers, timeout=self.timeout)
                elif method.upper() == "POST":
                    response = self.session.post(url, json=request_data, 
                                               headers=request_headers, timeout=self.timeout)
                elif method.upper() == "PUT":
                    response = self.session.put(url, json=request_data, 
                                              headers=request_headers, timeout=self.timeout)
                elif method.upper() == "DELETE":
                    response = self.session.delete(url, headers=request_headers, timeout=self.timeout)
                else:
                    raise ValueError(f"Unsupported HTTP method: {method}")
                
                end_time = datetime.now()
                response_time = (end_time - start_time).total_seconds()
                
                try:
                    response_data = response.json()
                except json.JSONDecodeError:
                    response_data = {"raw_response": response.text}
                
                return response.status_code, response_data, response_time
                
            except requests.exceptions.RequestException as e:
                if attempt == self.retry_attempts - 1:  # Last attempt
                    end_time = datetime.now()
                    response_time = (end_time - start_time).total_seconds()
                    return 0, {"error": str(e), "type": "connection_error"}, response_time
                continue
        
        end_time = datetime.now()
        response_time = (end_time - start_time).total_seconds()
        return 0, {"error": "Max retry attempts exceeded"}, response_time
    
    def _prepare_request_data(self, parameters: Optional[Dict[str, Any]]) -> Dict[str, Any]:
        """Prepare request data, converting types as needed."""
        if not parameters:
            return {}
        
        prepared_data = {}
        for key, value in parameters.items():
            if isinstance(value, datetime):
                prepared_data[key] = value.isoformat()
            else:
                prepared_data[key] = value
        
        return prepared_data
    
    def health_check(self) -> bool:
        """Check if the service is healthy."""
        try:
            status_code, _, _ = self.make_request("/health", "GET")
            return status_code == 200
        except Exception:
            return False
