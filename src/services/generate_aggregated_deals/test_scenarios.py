"""
Test scenarios for Generate Aggregated Deals service.
This module contains predefined test scenarios that can be used programmatically.
"""

from datetime import datetime, timedelta
from typing import List, Dict, Any


class GenerateAggregatedDealsTestScenarios:
    """Predefined test scenarios for Generate Aggregated Deals service."""
    
    @staticmethod
    def get_all_scenarios() -> List[Dict[str, Any]]:
        """Get all predefined test scenarios."""
        return [
            GenerateAggregatedDealsTestScenarios.valid_standard_manager(),
            GenerateAggregatedDealsTestScenarios.valid_different_manager(),
            GenerateAggregatedDealsTestScenarios.invalid_manager_code_low(),
            GenerateAggregatedDealsTestScenarios.invalid_manager_code_high(),
            GenerateAggregatedDealsTestScenarios.invalid_email_format(),
            GenerateAggregatedDealsTestScenarios.missing_required_parameter(),
            GenerateAggregatedDealsTestScenarios.invalid_date_format(),
            GenerateAggregatedDealsTestScenarios.future_date(),
            GenerateAggregatedDealsTestScenarios.edge_case_minimum_manager_code(),
            GenerateAggregatedDealsTestScenarios.edge_case_maximum_manager_code(),
            GenerateAggregatedDealsTestScenarios.special_characters_in_username(),
            GenerateAggregatedDealsTestScenarios.long_username(),
            GenerateAggregatedDealsTestScenarios.weekend_date(),
            GenerateAggregatedDealsTestScenarios.holiday_date(),
        ]
    
    @staticmethod
    def valid_standard_manager() -> Dict[str, Any]:
        """Standard valid request scenario."""
        return {
            "name": "Valid Request - Standard Manager",
            "description": "Test with valid parameters for a standard manager",
            "parameters": {
                "ManagerCode": 4000,
                "BoxDate": "2017-08-10",
                "UserName": "ATester",
                "UserEmail": "ATester@test.co.uk"
            },
            "expected_status": 200,
            "expected_response": {
                "success": True
            }
        }
    
    @staticmethod
    def valid_different_manager() -> Dict[str, Any]:
        """Valid request with different manager."""
        return {
            "name": "Valid Request - Different Manager",
            "description": "Test with valid parameters for a different manager",
            "parameters": {
                "ManagerCode": 5500,
                "BoxDate": "2023-12-15",
                "UserName": "TestUser2",
                "UserEmail": "testuser2@company.com"
            },
            "expected_status": 200,
            "expected_response": {
                "success": True
            }
        }
    
    @staticmethod
    def invalid_manager_code_low() -> Dict[str, Any]:
        """Manager code below minimum constraint."""
        return {
            "name": "Invalid Manager Code - Too Low",
            "description": "Test with manager code below minimum constraint",
            "parameters": {
                "ManagerCode": 500,
                "BoxDate": "2023-01-01",
                "UserName": "TestUser",
                "UserEmail": "test@example.com"
            },
            "expected_status": 400,
            "expected_response": {
                "error": "Invalid manager code"
            }
        }
    
    @staticmethod
    def invalid_manager_code_high() -> Dict[str, Any]:
        """Manager code above maximum constraint."""
        return {
            "name": "Invalid Manager Code - Too High",
            "description": "Test with manager code above maximum constraint",
            "parameters": {
                "ManagerCode": 15000,
                "BoxDate": "2023-01-01",
                "UserName": "TestUser",
                "UserEmail": "test@example.com"
            },
            "expected_status": 400,
            "expected_response": {
                "error": "Invalid manager code"
            }
        }
    
    @staticmethod
    def invalid_email_format() -> Dict[str, Any]:
        """Invalid email format scenario."""
        return {
            "name": "Invalid Email Format",
            "description": "Test with invalid email format",
            "parameters": {
                "ManagerCode": 4000,
                "BoxDate": "2023-01-01",
                "UserName": "TestUser",
                "UserEmail": "invalid-email"
            },
            "expected_status": 400,
            "expected_response": {
                "error": "Invalid email format"
            }
        }
    
    @staticmethod
    def missing_required_parameter() -> Dict[str, Any]:
        """Missing required parameter scenario."""
        return {
            "name": "Missing Required Parameter",
            "description": "Test with missing required UserName parameter",
            "parameters": {
                "ManagerCode": 4000,
                "BoxDate": "2023-01-01",
                "UserEmail": "test@example.com"
            },
            "expected_status": 400,
            "expected_response": {
                "error": "Missing required parameter: UserName"
            }
        }
    
    @staticmethod
    def invalid_date_format() -> Dict[str, Any]:
        """Invalid date format scenario."""
        return {
            "name": "Invalid Date Format",
            "description": "Test with invalid date format",
            "parameters": {
                "ManagerCode": 4000,
                "BoxDate": "invalid-date",
                "UserName": "TestUser",
                "UserEmail": "test@example.com"
            },
            "expected_status": 400,
            "expected_response": {
                "error": "Invalid date format"
            }
        }
    
    @staticmethod
    def future_date() -> Dict[str, Any]:
        """Future date scenario."""
        future_date = (datetime.now() + timedelta(days=365)).strftime("%Y-%m-%d")
        return {
            "name": "Future Date",
            "description": "Test with future date to verify business logic",
            "parameters": {
                "ManagerCode": 4000,
                "BoxDate": future_date,
                "UserName": "FutureUser",
                "UserEmail": "future@test.com"
            },
            "expected_status": 200,
            "expected_response": {
                "success": True,
                "warning": "Future date provided"
            }
        }
    
    @staticmethod
    def edge_case_minimum_manager_code() -> Dict[str, Any]:
        """Edge case with minimum valid manager code."""
        return {
            "name": "Edge Case - Minimum Manager Code",
            "description": "Test with minimum valid manager code (1000)",
            "parameters": {
                "ManagerCode": 1000,
                "BoxDate": "2023-06-15",
                "UserName": "MinManager",
                "UserEmail": "min@manager.com"
            },
            "expected_status": 200,
            "expected_response": {
                "success": True
            }
        }
    
    @staticmethod
    def edge_case_maximum_manager_code() -> Dict[str, Any]:
        """Edge case with maximum valid manager code."""
        return {
            "name": "Edge Case - Maximum Manager Code",
            "description": "Test with maximum valid manager code (9999)",
            "parameters": {
                "ManagerCode": 9999,
                "BoxDate": "2023-06-15",
                "UserName": "MaxManager",
                "UserEmail": "max@manager.com"
            },
            "expected_status": 200,
            "expected_response": {
                "success": True
            }
        }
    
    @staticmethod
    def special_characters_in_username() -> Dict[str, Any]:
        """Username with special characters."""
        return {
            "name": "Special Characters in Username",
            "description": "Test with username containing underscores and numbers",
            "parameters": {
                "ManagerCode": 4000,
                "BoxDate": "2023-06-15",
                "UserName": "test_user_123",
                "UserEmail": "test.user@example.com"
            },
            "expected_status": 200,
            "expected_response": {
                "success": True
            }
        }
    
    @staticmethod
    def long_username() -> Dict[str, Any]:
        """Username at maximum length."""
        return {
            "name": "Long Username",
            "description": "Test with username at maximum allowed length",
            "parameters": {
                "ManagerCode": 4000,
                "BoxDate": "2023-06-15",
                "UserName": "a" * 50,  # Maximum length
                "UserEmail": "long.user@example.com"
            },
            "expected_status": 200,
            "expected_response": {
                "success": True
            }
        }
    
    @staticmethod
    def weekend_date() -> Dict[str, Any]:
        """Weekend date scenario."""
        return {
            "name": "Weekend Date",
            "description": "Test with weekend date (Saturday)",
            "parameters": {
                "ManagerCode": 4000,
                "BoxDate": "2023-06-17",  # Saturday
                "UserName": "WeekendUser",
                "UserEmail": "weekend@test.com"
            },
            "expected_status": 200,
            "expected_response": {
                "success": True
            }
        }
    
    @staticmethod
    def holiday_date() -> Dict[str, Any]:
        """Holiday date scenario."""
        return {
            "name": "Holiday Date",
            "description": "Test with holiday date (Christmas)",
            "parameters": {
                "ManagerCode": 4000,
                "BoxDate": "2023-12-25",  # Christmas
                "UserName": "HolidayUser",
                "UserEmail": "holiday@test.com"
            },
            "expected_status": 200,
            "expected_response": {
                "success": True
            }
        }
