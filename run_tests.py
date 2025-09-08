#!/usr/bin/env python3
"""
Microservices Testing Framework - Main Entry Point

Usage:
    python run_tests.py --service <service_name> [--environment <env>] [--report]
    
Examples:
    python run_tests.py --service generate_aggregated_deals
    python run_tests.py --service generate_aggregated_deals --environment staging
    python run_tests.py --service generate_aggregated_deals --environment prod --report
"""

import argparse
import sys
import os
from colorama import Fore, Style, init

sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from framework.test_runner import TestRunner
from framework.config_manager import ConfigManager

init(autoreset=True)


def main():
    parser = argparse.ArgumentParser(
        description="Microservices Testing Framework",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s --service generate_aggregated_deals
  %(prog)s --service generate_aggregated_deals --environment staging
  %(prog)s --service generate_aggregated_deals --environment prod --report
  %(prog)s --list-services
  %(prog)s --list-environments
        """
    )
    
    parser.add_argument(
        '--service', '-s',
        help='Name of the service to test'
    )
    
    parser.add_argument(
        '--environment', '-e',
        help='Environment to run tests in (default: configured default)'
    )
    
    parser.add_argument(
        '--report', '-r',
        action='store_true',
        help='Generate HTML test report'
    )
    
    parser.add_argument(
        '--list-services',
        action='store_true',
        help='List all available services'
    )
    
    parser.add_argument(
        '--list-environments',
        action='store_true',
        help='List all available environments'
    )
    
    parser.add_argument(
        '--config-dir',
        default='config',
        help='Configuration directory path (default: config)'
    )
    
    args = parser.parse_args()
    
    try:
        config_manager = ConfigManager(args.config_dir)
        
        if args.list_services:
            services = config_manager.get_available_services()
            print(f"\n{Fore.CYAN}Available Services:")
            for service in services:
                print(f"  - {service}")
            print()
            return 0
        
        if args.list_environments:
            environments = config_manager.get_available_environments()
            print(f"\n{Fore.CYAN}Available Environments:")
            for env in environments:
                env_config = config_manager.get_environment_config(env)
                print(f"  - {env}: {env_config.get('name', env)} ({env_config.get('base_url', 'N/A')})")
            print()
            return 0
        
        if not args.service:
            print(f"{Fore.RED}Error: --service is required")
            parser.print_help()
            return 1
        
        available_services = config_manager.get_available_services()
        if args.service not in available_services:
            print(f"{Fore.RED}Error: Service '{args.service}' not found.")
            print(f"Available services: {', '.join(available_services)}")
            return 1
        
        if args.environment:
            available_environments = config_manager.get_available_environments()
            if args.environment not in available_environments:
                print(f"{Fore.RED}Error: Environment '{args.environment}' not found.")
                print(f"Available environments: {', '.join(available_environments)}")
                return 1
        
        test_runner = TestRunner(args.config_dir)
        results = test_runner.run_service_tests(args.service, args.environment)
        
        if args.report:
            report_file = test_runner.generate_report()
            print(f"{Fore.GREEN}Report saved to: {report_file}")
        
        failed_tests = sum(1 for r in results if r.status == "FAILED")
        return 1 if failed_tests > 0 else 0
        
    except Exception as e:
        print(f"{Fore.RED}Error: {str(e)}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
