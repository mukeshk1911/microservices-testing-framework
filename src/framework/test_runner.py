import json
import os
from datetime import datetime
from typing import Dict, Any, List, Optional
from colorama import Fore, Style, init

from .config_manager import ConfigManager
from .service_client import ServiceClient
from .validator import ParameterValidator

init(autoreset=True)


class TestResult:
    """Represents the result of a single test scenario."""
    
    def __init__(self, scenario_name: str, description: str):
        self.scenario_name = scenario_name
        self.description = description
        self.status = "PENDING"
        self.start_time = None
        self.end_time = None
        self.response_time = 0.0
        self.expected_status = None
        self.actual_status = None
        self.expected_response = None
        self.actual_response = None
        self.validation_errors = []
        self.error_message = None
    
    def mark_started(self):
        self.start_time = datetime.now()
        self.status = "RUNNING"
    
    def mark_passed(self, response_time: float, actual_status: int, actual_response: Dict[str, Any]):
        self.end_time = datetime.now()
        self.status = "PASSED"
        self.response_time = response_time
        self.actual_status = actual_status
        self.actual_response = actual_response
    
    def mark_failed(self, error_message: str, response_time: float = 0.0, 
                   actual_status: int = None, actual_response: Dict[str, Any] = None):
        self.end_time = datetime.now()
        self.status = "FAILED"
        self.error_message = error_message
        self.response_time = response_time
        self.actual_status = actual_status
        self.actual_response = actual_response
    
    def mark_skipped(self, reason: str):
        self.end_time = datetime.now()
        self.status = "SKIPPED"
        self.error_message = reason


class TestRunner:
    """Main test runner for microservices testing framework."""
    
    def __init__(self, config_dir: str = "config"):
        self.config_manager = ConfigManager(config_dir)
        self.results = []
        self.current_environment = None
        self.current_service = None
    
    def run_service_tests(self, service_name: str, environment: str = None) -> List[TestResult]:
        """
        Run all test scenarios for a specific service in the given environment.
        
        Args:
            service_name: Name of the service to test
            environment: Environment to run tests in (defaults to configured default)
            
        Returns:
            List of TestResult objects
        """
        if environment is None:
            environment = self.config_manager.default_environment
        
        self.current_environment = environment
        self.current_service = service_name
        
        print(f"\n{Fore.CYAN}{'='*60}")
        print(f"Running tests for service: {Fore.YELLOW}{service_name}")
        print(f"Environment: {Fore.YELLOW}{environment}")
        print(f"{'='*60}{Style.RESET_ALL}")
        
        try:
            env_config = self.config_manager.get_environment_config(environment)
            service_config = self.config_manager.load_service_config(service_name)
            
            client = ServiceClient(
                base_url=env_config['base_url'],
                default_headers=env_config.get('headers', {}),
                timeout=env_config.get('timeout', 30),
                retry_attempts=env_config.get('retry_attempts', 3)
            )
            
            validator = ParameterValidator(service_config.get('parameters', {}))
            
            test_scenarios = service_config.get('test_scenarios', [])
            
            if not test_scenarios:
                print(f"{Fore.YELLOW}No test scenarios found for service {service_name}")
                return []
            
            print(f"\n{Fore.GREEN}Found {len(test_scenarios)} test scenarios")
            print(f"Service endpoint: {service_config['service']['endpoint']}")
            print(f"HTTP method: {service_config['service']['method']}\n")
            
            for i, scenario in enumerate(test_scenarios, 1):
                result = self._run_single_test(client, validator, service_config, scenario, i, len(test_scenarios))
                self.results.append(result)
            
            self._print_test_summary()
            
            return self.results
            
        except Exception as e:
            print(f"{Fore.RED}Error running tests: {str(e)}")
            return []
    
    def _run_single_test(self, client: ServiceClient, validator: ParameterValidator, 
                        service_config: Dict[str, Any], scenario: Dict[str, Any], 
                        test_num: int, total_tests: int) -> TestResult:
        """Run a single test scenario."""
        
        scenario_name = scenario.get('name', f'Test {test_num}')
        description = scenario.get('description', '')
        
        result = TestResult(scenario_name, description)
        result.expected_status = scenario.get('expected_status')
        result.expected_response = scenario.get('expected_response')
        
        print(f"{Fore.BLUE}[{test_num}/{total_tests}] {scenario_name}")
        print(f"  Description: {description}")
        
        result.mark_started()
        
        try:
            parameters = scenario.get('parameters', {})
            
            validation_errors = validator.validate_parameters(parameters)
            result.validation_errors = validation_errors
            
            if result.expected_status == 400 and validation_errors:
                print(f"  {Fore.YELLOW}Parameters failed validation as expected: {validation_errors[0]}")
                result.mark_passed(0.0, 400, {"error": validation_errors[0]})
                print(f"  {Fore.GREEN}✓ PASSED\n")
                return result
            
            if validation_errors and result.expected_status != 400:
                error_msg = f"Parameter validation failed: {', '.join(validation_errors)}"
                result.mark_failed(error_msg)
                print(f"  {Fore.RED}✗ FAILED: {error_msg}\n")
                return result
            
            endpoint = service_config['service']['endpoint']
            method = service_config['service']['method']
            
            print(f"  Making {method} request to {endpoint}")
            print(f"  Parameters: {json.dumps(parameters, indent=2)}")
            
            status_code, response_data, response_time = client.make_request(
                endpoint, method, parameters
            )
            
            print(f"  Response time: {response_time:.3f}s")
            print(f"  Status code: {status_code}")
            
            if self._validate_response(result, status_code, response_data):
                result.mark_passed(response_time, status_code, response_data)
                print(f"  {Fore.GREEN}✓ PASSED\n")
            else:
                error_msg = f"Response validation failed. Expected status: {result.expected_status}, Got: {status_code}"
                result.mark_failed(error_msg, response_time, status_code, response_data)
                print(f"  {Fore.RED}✗ FAILED: {error_msg}\n")
            
        except Exception as e:
            result.mark_failed(f"Test execution error: {str(e)}")
            print(f"  {Fore.RED}✗ FAILED: {str(e)}\n")
        
        return result
    
    def _validate_response(self, result: TestResult, status_code: int, response_data: Dict[str, Any]) -> bool:
        """Validate response against expected values."""
        if result.expected_status and status_code != result.expected_status:
            return False
        
        if result.expected_response:
            for key, expected_value in result.expected_response.items():
                if key not in response_data:
                    return False
                if response_data[key] != expected_value:
                    return False
        
        return True
    
    def _print_test_summary(self):
        """Print a summary of test results."""
        if not self.results:
            return
        
        passed = sum(1 for r in self.results if r.status == "PASSED")
        failed = sum(1 for r in self.results if r.status == "FAILED")
        skipped = sum(1 for r in self.results if r.status == "SKIPPED")
        total = len(self.results)
        
        print(f"\n{Fore.CYAN}{'='*60}")
        print(f"TEST SUMMARY")
        print(f"{'='*60}")
        print(f"Total tests: {total}")
        print(f"{Fore.GREEN}Passed: {passed}")
        print(f"{Fore.RED}Failed: {failed}")
        print(f"{Fore.YELLOW}Skipped: {skipped}")
        
        success_rate = (passed / total * 100) if total > 0 else 0
        print(f"Success rate: {success_rate:.1f}%")
        
        if failed > 0:
            print(f"\n{Fore.RED}Failed tests:")
            for result in self.results:
                if result.status == "FAILED":
                    print(f"  - {result.scenario_name}: {result.error_message}")
        
        print(f"{Fore.CYAN}{'='*60}{Style.RESET_ALL}\n")
    
    def generate_report(self, output_dir: str = "reports") -> str:
        """Generate detailed HTML test report."""
        os.makedirs(output_dir, exist_ok=True)
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        report_file = os.path.join(output_dir, f"test_report_{self.current_service}_{self.current_environment}_{timestamp}.html")
        
        html_content = self._generate_html_report()
        
        with open(report_file, 'w') as f:
            f.write(html_content)
        
        print(f"{Fore.GREEN}Test report generated: {report_file}")
        return report_file
    
    def _generate_html_report(self) -> str:
        """Generate HTML content for the test report."""
        passed = sum(1 for r in self.results if r.status == "PASSED")
        failed = sum(1 for r in self.results if r.status == "FAILED")
        total = len(self.results)
        success_rate = (passed / total * 100) if total > 0 else 0
        
        html = f"""
<!DOCTYPE html>
<html>
<head>
    <title>Test Report - {self.current_service}</title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 20px; }}
        .header {{ background-color: #f0f0f0; padding: 20px; border-radius: 5px; }}
        .summary {{ margin: 20px 0; }}
        .test-result {{ margin: 10px 0; padding: 15px; border-radius: 5px; }}
        .passed {{ background-color: #d4edda; border-left: 5px solid #28a745; }}
        .failed {{ background-color: #f8d7da; border-left: 5px solid #dc3545; }}
        .details {{ margin-top: 10px; font-size: 0.9em; }}
        .code {{ background-color: #f8f9fa; padding: 10px; border-radius: 3px; font-family: monospace; }}
    </style>
</head>
<body>
    <div class="header">
        <h1>Microservices Test Report</h1>
        <p><strong>Service:</strong> {self.current_service}</p>
        <p><strong>Environment:</strong> {self.current_environment}</p>
        <p><strong>Generated:</strong> {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}</p>
    </div>
    
    <div class="summary">
        <h2>Summary</h2>
        <p><strong>Total Tests:</strong> {total}</p>
        <p><strong>Passed:</strong> {passed}</p>
        <p><strong>Failed:</strong> {failed}</p>
        <p><strong>Success Rate:</strong> {success_rate:.1f}%</p>
    </div>
    
    <h2>Test Results</h2>
"""
        
        for result in self.results:
            status_class = result.status.lower()
            html += f"""
    <div class="test-result {status_class}">
        <h3>{result.scenario_name}</h3>
        <p>{result.description}</p>
        <div class="details">
            <p><strong>Status:</strong> {result.status}</p>
            <p><strong>Response Time:</strong> {result.response_time:.3f}s</p>
            <p><strong>Expected Status:</strong> {result.expected_status}</p>
            <p><strong>Actual Status:</strong> {result.actual_status}</p>
"""
            
            if result.error_message:
                html += f"<p><strong>Error:</strong> {result.error_message}</p>"
            
            if result.actual_response:
                html += f"""
            <p><strong>Response:</strong></p>
            <div class="code">{json.dumps(result.actual_response, indent=2)}</div>
"""
            
            html += """
        </div>
    </div>
"""
        
        html += """
</body>
</html>
"""
        return html
