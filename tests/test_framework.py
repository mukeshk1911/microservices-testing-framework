"""
Unit tests for the microservices testing framework.
"""

import unittest
import os
import tempfile
import yaml
from unittest.mock import patch, MagicMock

import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from framework.config_manager import ConfigManager
from framework.validator import ParameterValidator
from framework.service_client import ServiceClient
from framework.test_runner import TestRunner, TestResult


class TestConfigManager(unittest.TestCase):
    """Test cases for ConfigManager."""
    
    def setUp(self):
        self.temp_dir = tempfile.mkdtemp()
        self.config_dir = os.path.join(self.temp_dir, 'config')
        os.makedirs(self.config_dir)
        os.makedirs(os.path.join(self.config_dir, 'services'))
        
        env_config = {
            'environments': {
                'test': {
                    'name': 'Test Environment',
                    'base_url': 'https://test.example.com',
                    'timeout': 30
                }
            },
            'default_environment': 'test'
        }
        
        with open(os.path.join(self.config_dir, 'environments.yaml'), 'w') as f:
            yaml.dump(env_config, f)
        
        service_config = {
            'service': {
                'name': 'Test Service',
                'endpoint': '/api/test',
                'method': 'POST'
            },
            'parameters': {
                'test_param': {
                    'type': 'string',
                    'required': True
                }
            }
        }
        
        with open(os.path.join(self.config_dir, 'services', 'test_service.yaml'), 'w') as f:
            yaml.dump(service_config, f)
    
    def test_load_environments(self):
        """Test loading environment configurations."""
        config_manager = ConfigManager(self.config_dir)
        
        self.assertIn('test', config_manager.environments)
        self.assertEqual(config_manager.default_environment, 'test')
        
        env_config = config_manager.get_environment_config('test')
        self.assertEqual(env_config['base_url'], 'https://test.example.com')
    
    def test_load_service_config(self):
        """Test loading service configurations."""
        config_manager = ConfigManager(self.config_dir)
        
        service_config = config_manager.load_service_config('test_service')
        self.assertEqual(service_config['service']['name'], 'Test Service')
        self.assertIn('test_param', service_config['parameters'])
    
    def test_get_available_services(self):
        """Test getting available services."""
        config_manager = ConfigManager(self.config_dir)
        
        services = config_manager.get_available_services()
        self.assertIn('test_service', services)


class TestParameterValidator(unittest.TestCase):
    """Test cases for ParameterValidator."""
    
    def setUp(self):
        self.parameter_config = {
            'manager_code': {
                'type': 'int',
                'required': True,
                'constraints': {
                    'min': 1000,
                    'max': 9999
                }
            },
            'email': {
                'type': 'string',
                'required': True,
                'constraints': {
                    'pattern': r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
                }
            },
            'optional_param': {
                'type': 'string',
                'required': False
            }
        }
        
        self.validator = ParameterValidator(self.parameter_config)
    
    def test_valid_parameters(self):
        """Test validation with valid parameters."""
        parameters = {
            'manager_code': 4000,
            'email': 'test@example.com'
        }
        
        errors = self.validator.validate_parameters(parameters)
        self.assertEqual(len(errors), 0)
    
    def test_missing_required_parameter(self):
        """Test validation with missing required parameter."""
        parameters = {
            'manager_code': 4000
        }
        
        errors = self.validator.validate_parameters(parameters)
        self.assertTrue(any('Missing required parameter: email' in error for error in errors))
    
    def test_invalid_type(self):
        """Test validation with invalid parameter type."""
        parameters = {
            'manager_code': 'not_an_int',
            'email': 'test@example.com'
        }
        
        errors = self.validator.validate_parameters(parameters)
        self.assertTrue(any('must be of type int' in error for error in errors))
    
    def test_constraint_violation(self):
        """Test validation with constraint violations."""
        parameters = {
            'manager_code': 500,  # Below minimum
            'email': 'invalid-email'  # Invalid format
        }
        
        errors = self.validator.validate_parameters(parameters)
        self.assertTrue(len(errors) >= 2)


class TestServiceClient(unittest.TestCase):
    """Test cases for ServiceClient."""
    
    @patch('requests.Session.post')
    def test_make_request_success(self, mock_post):
        """Test successful API request."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {'success': True}
        mock_post.return_value = mock_response
        
        client = ServiceClient('https://api.example.com')
        status_code, response_data, response_time = client.make_request('/test', 'POST', {'param': 'value'})
        
        self.assertEqual(status_code, 200)
        self.assertEqual(response_data['success'], True)
        self.assertGreater(response_time, 0)
    
    @patch('requests.Session.post')
    def test_make_request_failure(self, mock_post):
        """Test API request failure."""
        mock_response = MagicMock()
        mock_response.status_code = 400
        mock_response.json.return_value = {'error': 'Bad Request'}
        mock_post.return_value = mock_response
        
        client = ServiceClient('https://api.example.com')
        status_code, response_data, response_time = client.make_request('/test', 'POST', {'param': 'value'})
        
        self.assertEqual(status_code, 400)
        self.assertEqual(response_data['error'], 'Bad Request')


class TestTestResult(unittest.TestCase):
    """Test cases for TestResult."""
    
    def test_test_result_lifecycle(self):
        """Test TestResult state transitions."""
        result = TestResult('Test Scenario', 'Test description')
        
        self.assertEqual(result.status, 'PENDING')
        
        result.mark_started()
        self.assertEqual(result.status, 'RUNNING')
        self.assertIsNotNone(result.start_time)
        
        result.mark_passed(0.5, 200, {'success': True})
        self.assertEqual(result.status, 'PASSED')
        self.assertEqual(result.response_time, 0.5)
        self.assertEqual(result.actual_status, 200)
        self.assertIsNotNone(result.end_time)
    
    def test_test_result_failure(self):
        """Test TestResult failure state."""
        result = TestResult('Test Scenario', 'Test description')
        
        result.mark_failed('Test failed', 0.3, 500, {'error': 'Internal Server Error'})
        
        self.assertEqual(result.status, 'FAILED')
        self.assertEqual(result.error_message, 'Test failed')
        self.assertEqual(result.response_time, 0.3)
        self.assertEqual(result.actual_status, 500)


if __name__ == '__main__':
    unittest.main()
