#!/usr/bin/env python3
"""
Demonstration script for the Microservices Testing Framework.
This script shows how to use the framework programmatically and via CLI.
"""

import subprocess
import sys
import os
import time
from colorama import Fore, Style, init

init(autoreset=True)

def run_command(command, description):
    """Run a command and display the output."""
    print(f"\n{Fore.CYAN}{'='*60}")
    print(f"{description}")
    print(f"Command: {command}")
    print(f"{'='*60}{Style.RESET_ALL}")
    
    try:
        result = subprocess.run(command, shell=True, capture_output=True, text=True, cwd=os.path.dirname(__file__))
        
        if result.stdout:
            print(result.stdout)
        
        if result.stderr:
            print(f"{Fore.RED}Error output:")
            print(result.stderr)
        
        if result.returncode == 0:
            print(f"{Fore.GREEN}✓ Command completed successfully")
        else:
            print(f"{Fore.RED}✗ Command failed with return code {result.returncode}")
        
        return result.returncode == 0
        
    except Exception as e:
        print(f"{Fore.RED}Error running command: {e}")
        return False

def main():
    """Main demonstration function."""
    print(f"{Fore.YELLOW}{'='*80}")
    print(f"MICROSERVICES TESTING FRAMEWORK DEMONSTRATION")
    print(f"{'='*80}{Style.RESET_ALL}")
    
    print(f"\n{Fore.GREEN}This demonstration will show you how to use the microservices testing framework.")
    print(f"The framework allows you to test services across multiple environments")
    print(f"by simply changing configuration files.{Style.RESET_ALL}")
    
    run_command(
        "python run_tests.py --list-services",
        "Step 1: List Available Services"
    )
    
    run_command(
        "python run_tests.py --list-environments", 
        "Step 2: List Available Environments"
    )
    
    run_command(
        "python run_tests.py --help",
        "Step 3: Show Framework Help"
    )
    
    print(f"\n{Fore.YELLOW}Note: The following tests require a running mock server.")
    print(f"Please start the mock server in another terminal with:")
    print(f"  cd examples && python mock_server.py")
    print(f"Press Enter to continue when the server is running...{Style.RESET_ALL}")
    input()
    
    run_command(
        "python run_tests.py --service generate_aggregated_deals --environment dev",
        "Step 4: Run Tests in Development Environment"
    )
    
    run_command(
        "python run_tests.py --service generate_aggregated_deals --environment staging --report",
        "Step 5: Run Tests in Staging Environment with HTML Report"
    )
    
    run_command(
        "python run_tests.py --service generate_aggregated_deals --environment prod --report",
        "Step 6: Run Tests in Production Environment with HTML Report"
    )
    
    run_command(
        "ls -la reports/",
        "Step 7: Show Generated Test Reports"
    )
    
    run_command(
        "python -m pytest tests/ -v",
        "Step 8: Run Framework Unit Tests"
    )
    
    print(f"\n{Fore.GREEN}{'='*80}")
    print(f"DEMONSTRATION COMPLETE!")
    print(f"{'='*80}")
    print(f"\nKey Features Demonstrated:")
    print(f"✓ Environment switching via configuration")
    print(f"✓ Automatic execution of all test scenarios")
    print(f"✓ Parameter validation and constraint checking")
    print(f"✓ HTML report generation")
    print(f"✓ Comprehensive test coverage")
    print(f"✓ Framework unit testing")
    print(f"\nNext Steps:")
    print(f"1. Review the generated HTML reports in the reports/ directory")
    print(f"2. Examine the configuration files in config/")
    print(f"3. Read the USAGE_GUIDE.md for detailed instructions")
    print(f"4. Create your own service configurations")
    print(f"{Style.RESET_ALL}")

if __name__ == "__main__":
    main()
