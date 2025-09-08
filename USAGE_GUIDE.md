# Microservices Testing Framework - Usage Guide

## Overview

This framework allows you to test microservices across multiple environments by simply changing configuration files. You trigger testing for a specific service once, and the framework automatically executes all predefined test scenarios and validates the results.

## Quick Start

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Configure Environments
Edit `config/environments.yaml` to define your testing environments:

```yaml
environments:
  dev:
    name: "Development"
    base_url: "https://dev-api.example.com"
    timeout: 30
    retry_attempts: 3
    headers:
      Content-Type: "application/json"
      Authorization: "Bearer dev-token-123"
  
  staging:
    name: "Staging"
    base_url: "https://staging-api.example.com"
    timeout: 45
    retry_attempts: 5
    headers:
      Content-Type: "application/json"
      Authorization: "Bearer staging-token-456"
```

### 3. Define Service Test Scenarios
Create a service configuration file in `config/services/your_service.yaml`:

```yaml
service:
  name: "Your Service Name"
  description: "Service description"
  endpoint: "/api/v1/your-endpoint"
  method: "POST"
  
parameters:
  YourParam:
    type: "int"
    required: true
    description: "Parameter description"
    constraints:
      min: 1000
      max: 9999
    example: 4000

test_scenarios:
  - name: "Valid Request"
    description: "Test with valid parameters"
    parameters:
      YourParam: 4000
    expected_status: 200
    expected_response:
      success: true
```

### 4. Run Tests
```bash
# Test a service in the default environment
python run_tests.py --service your_service

# Test in a specific environment
python run_tests.py --service your_service --environment staging

# Generate HTML report
python run_tests.py --service your_service --environment prod --report
```

## Command Line Interface

### Basic Commands
```bash
# List available services
python run_tests.py --list-services

# List available environments
python run_tests.py --list-environments

# Run tests for a service
python run_tests.py --service SERVICE_NAME [--environment ENV] [--report]
```

### Options
- `--service, -s`: Name of the service to test (required)
- `--environment, -e`: Environment to run tests in (optional, uses default if not specified)
- `--report, -r`: Generate HTML test report
- `--list-services`: List all available services
- `--list-environments`: List all available environments
- `--config-dir`: Configuration directory path (default: config)

## Example: Generate Aggregated Deals Service

The framework includes a complete example implementation for the "Generate Aggregated Deals" service.

### Service Parameters
- **ManagerCode** (int, required): UV's manager code (1000-9999)
- **BoxDate** (datetime, required): Date for processing (YYYY-MM-DD format)
- **UserName** (string, required): Username for email (3-50 chars, alphanumeric + underscore)
- **UserEmail** (string, required): Email address (valid email format)

### Running the Example
```bash
# Test the example service
python run_tests.py --service generate_aggregated_deals

# Test in staging environment with report
python run_tests.py --service generate_aggregated_deals --environment staging --report
```

### Example Test Scenarios
The framework automatically runs these test scenarios:
1. **Valid Request - Standard Manager**: Tests with valid parameters
2. **Valid Request - Different Manager**: Tests with different valid parameters
3. **Invalid Manager Code - Too Low**: Tests parameter validation (manager code < 1000)
4. **Invalid Manager Code - Too High**: Tests parameter validation (manager code > 9999)
5. **Invalid Email Format**: Tests email format validation
6. **Missing Required Parameter**: Tests required parameter validation
7. **Invalid Date Format**: Tests date format validation
8. **Future Date**: Tests business logic with future dates

## Configuration Files

### Environment Configuration (`config/environments.yaml`)
```yaml
environments:
  environment_name:
    name: "Display Name"
    base_url: "https://api.example.com"
    timeout: 30                    # Request timeout in seconds
    retry_attempts: 3              # Number of retry attempts
    headers:                       # Default headers for all requests
      Content-Type: "application/json"
      Authorization: "Bearer token"

default_environment: "dev"         # Default environment if not specified
```

### Service Configuration (`config/services/service_name.yaml`)
```yaml
service:
  name: "Service Display Name"
  description: "Service description"
  endpoint: "/api/v1/endpoint"     # API endpoint path
  method: "POST"                   # HTTP method

parameters:
  ParameterName:
    type: "int|string|datetime|bool|float"
    required: true|false
    description: "Parameter description"
    constraints:                   # Optional constraints
      min: 1000                   # For int/float
      max: 9999                   # For int/float
      min_length: 3               # For string
      max_length: 50              # For string
      pattern: "regex_pattern"    # For string
      format: "%Y-%m-%d"          # For datetime
    example: "Example value"

test_scenarios:
  - name: "Scenario Name"
    description: "Scenario description"
    parameters:                    # Parameters to send
      ParameterName: value
    expected_status: 200          # Expected HTTP status code
    expected_response:            # Expected response content (optional)
      key: value
```

## Parameter Types and Validation

### Supported Types
- **int**: Integer values
- **string**: Text values
- **datetime**: Date/time values (ISO format or custom format)
- **bool**: Boolean values
- **float**: Floating-point numbers

### Constraint Types
- **min/max**: Numeric range validation
- **min_length/max_length**: String length validation
- **pattern**: Regular expression validation for strings
- **format**: Date format validation for datetime parameters

## Test Reports

### Console Output
The framework provides colored console output showing:
- Test progress with scenario names and descriptions
- Parameter validation results
- API request/response details
- Response times
- Pass/fail status for each scenario
- Summary with success rate

### HTML Reports
When using the `--report` flag, the framework generates detailed HTML reports containing:
- Test summary with pass/fail counts
- Individual test results with full details
- Request parameters and response data
- Response times and status codes
- Error messages for failed tests

Reports are saved to the `reports/` directory with timestamps.

## Adding New Services

### 1. Create Service Configuration
Create a new YAML file in `config/services/` with your service definition.

### 2. Define Parameters
Specify all service parameters with types, constraints, and validation rules.

### 3. Create Test Scenarios
Define comprehensive test scenarios covering:
- Valid requests with different parameter combinations
- Invalid parameter validation (missing, wrong type, constraint violations)
- Edge cases and boundary conditions
- Business logic validation

### 4. Optional: Create Specialized Client
For complex services, you can create a specialized client in `src/services/your_service/`:
- `client.py`: Service-specific client with business logic
- `test_scenarios.py`: Programmatic test scenario definitions

## Best Practices

### Test Scenario Design
- Cover both positive and negative test cases
- Test parameter validation thoroughly
- Include edge cases and boundary conditions
- Test business logic and error handling
- Use descriptive names and descriptions

### Environment Configuration
- Use different base URLs for each environment
- Configure appropriate timeouts and retry settings
- Include necessary authentication headers
- Keep sensitive data in environment variables

### Parameter Validation
- Define clear constraints for all parameters
- Use appropriate data types
- Include helpful error messages
- Test validation rules thoroughly

## Troubleshooting

### Common Issues
1. **Service not found**: Check that the service configuration file exists in `config/services/`
2. **Environment not found**: Verify environment name in `config/environments.yaml`
3. **Connection errors**: Check base URL and network connectivity
4. **Validation errors**: Review parameter constraints and test data

### Debug Mode
For debugging, you can:
- Check console output for detailed error messages
- Review generated HTML reports for full request/response details
- Examine configuration files for syntax errors
- Use the mock server for local testing

## Mock Server for Testing

The framework includes a mock server for testing purposes:

```bash
# Start the mock server
cd examples
pip install flask==2.3.3
python mock_server.py
```

The mock server simulates the "Generate Aggregated Deals" service and can be used for framework development and testing.
