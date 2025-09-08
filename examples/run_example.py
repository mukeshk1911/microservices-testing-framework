#!/usr/bin/env python3
"""
Example script demonstrating how to use the microservices testing framework.
"""

import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from framework.test_runner import TestRunner
from framework.config_manager import ConfigManager
from services.generate_aggregated_deals.client import GenerateAggregatedDealsClient
from services.generate_aggregated_deals.test_scenarios import GenerateAggregatedDealsTestScenarios


def main():
    print("Microservices Testing Framework - Example Usage")
    print("=" * 60)
    
    print("\n1. Running tests using the main test runner:")
    test_runner = TestRunner('../config')
    
    try:
        results = test_runner.run_service_tests('generate_aggregated_deals', 'dev')
        
        report_file = test_runner.generate_report('../reports')
        print(f"Report generated: {report_file}")
        
    except Exception as e:
        print(f"Error running tests: {e}")
    
    print("\n2. Using the specialized client directly:")
    
    try:
        config_manager = ConfigManager('../config')
        env_config = config_manager.get_environment_config('dev')
        
        client = GenerateAggregatedDealsClient(
            base_url=env_config['base_url'],
            default_headers=env_config.get('headers', {}),
            timeout=env_config.get('timeout', 30)
        )
        
        service_info = client.get_service_info()
        print(f"Service: {service_info['name']}")
        print(f"Endpoint: {service_info['endpoint']}")
        
        status_code, response, response_time = client.generate_aggregated_deals(
            manager_code=4000,
            box_date="2023-12-15",
            user_name="ExampleUser",
            user_email="example@test.com"
        )
        
        print(f"Status: {status_code}")
        print(f"Response time: {response_time:.3f}s")
        print(f"Response: {response}")
        
    except Exception as e:
        print(f"Error using client: {e}")
    
    print("\n3. Using predefined test scenarios:")
    
    scenarios = GenerateAggregatedDealsTestScenarios.get_all_scenarios()
    print(f"Available scenarios: {len(scenarios)}")
    
    for i, scenario in enumerate(scenarios[:3], 1):  # Show first 3 scenarios
        print(f"  {i}. {scenario['name']}: {scenario['description']}")
    
    print(f"\n... and {len(scenarios) - 3} more scenarios")


if __name__ == "__main__":
    main()
