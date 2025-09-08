# Microservices Testing Framework

A comprehensive testing framework that allows you to run tests for microservices in multiple environments by simply changing configuration files.

## Features

- **Environment-based Configuration**: Switch between different environments (dev, staging, prod) via configuration
- **Service-specific Testing**: Trigger testing for specific services with all predefined scenarios
- **Automated Test Execution**: Run all associated test scenarios for a service with a single command
- **Parameter Validation**: Validate service parameters according to defined constraints
- **Comprehensive Reporting**: Generate detailed test reports with results and metrics

## Quick Start

1. Configure your environments in `config/environments.yaml`
2. Define your service test scenarios in `config/services/`
3. Run tests: `python run_tests.py --service generate_aggregated_deals --environment dev`

## Example Service: Generate Aggregated Deals

The framework includes an example implementation for the "Generate Aggregated Deals" service with the following parameters:

- **ManagerCode** (int, required): UV's manager code
- **BoxDate** (datetime, required): The date for which to process the csv file
- **UserName** (string, required): Username used for the email
- **UserEmail** (string, required): Email address used for the email

## Project Structure

```
microservices-testing-framework/
├── config/
│   ├── environments.yaml
│   └── services/
│       └── generate_aggregated_deals.yaml
├── src/
│   ├── framework/
│   │   ├── __init__.py
│   │   ├── test_runner.py
│   │   ├── config_manager.py
│   │   ├── service_client.py
│   │   └── validator.py
│   └── services/
│       └── generate_aggregated_deals/
│           ├── __init__.py
│           ├── client.py
│           └── test_scenarios.py
├── tests/
├── reports/
├── requirements.txt
└── run_tests.py
```
