# Microservices Testing Framework - Architecture

## Overview

The Microservices Testing Framework is designed with a modular architecture that separates concerns and allows for easy extension and maintenance. The framework follows object-oriented design principles and uses configuration-driven testing.

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                    Microservices Testing Framework              │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  ┌─────────────────┐    ┌─────────────────┐    ┌──────────────┐ │
│  │   CLI Interface │    │  Configuration  │    │   Reports    │ │
│  │   (run_tests.py)│    │    Manager      │    │  Generator   │ │
│  └─────────────────┘    └─────────────────┘    └──────────────┘ │
│           │                       │                     │       │
│           └───────────────────────┼─────────────────────┘       │
│                                   │                             │
│  ┌─────────────────────────────────┼─────────────────────────────┐ │
│  │                Test Runner      │                             │ │
│  │  ┌─────────────────┐    ┌──────┴──────┐    ┌──────────────┐  │ │
│  │  │   Parameter     │    │   Service   │    │ Test Result  │  │ │
│  │  │   Validator     │    │   Client    │    │   Manager    │  │ │
│  │  └─────────────────┘    └─────────────┘    └──────────────┘  │ │
│  └─────────────────────────────────────────────────────────────┘ │
│                                   │                             │
│  ┌─────────────────────────────────┼─────────────────────────────┐ │
│  │              Service Layer      │                             │ │
│  │  ┌─────────────────┐    ┌──────┴──────┐    ┌──────────────┐  │ │
│  │  │   Specialized   │    │   HTTP      │    │ Test Scenario│  │ │
│  │  │    Clients      │    │   Client    │    │  Definitions │  │ │
│  │  └─────────────────┘    └─────────────┘    └──────────────┘  │ │
│  └─────────────────────────────────────────────────────────────┘ │
│                                   │                             │
│  ┌─────────────────────────────────┼─────────────────────────────┐ │
│  │           Configuration Layer   │                             │ │
│  │  ┌─────────────────┐    ┌──────┴──────┐    ┌──────────────┐  │ │
│  │  │  Environment    │    │   Service   │    │  Parameter   │  │ │
│  │  │    Configs      │    │   Configs   │    │ Constraints  │  │ │
│  │  └─────────────────┘    └─────────────┘    └──────────────┘  │ │
│  └─────────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────────┘
```

## Core Components

### 1. Configuration Manager (`src/framework/config_manager.py`)

**Purpose**: Manages loading and accessing configuration files for environments and services.

**Key Features**:
- Loads environment configurations from YAML files
- Caches service configurations for performance
- Provides validation for configuration structure
- Supports multiple configuration directories

**Methods**:
- `get_environment_config(environment)`: Get configuration for specific environment
- `load_service_config(service_name)`: Load service configuration
- `get_available_environments()`: List available environments
- `get_available_services()`: List available services

### 2. Parameter Validator (`src/framework/validator.py`)

**Purpose**: Validates service parameters according to defined constraints and types.

**Key Features**:
- Type validation (int, string, datetime, bool, float)
- Constraint validation (min/max, length, patterns)
- Required parameter checking
- Detailed error reporting

**Validation Types**:
- **Integer**: Range validation (min/max)
- **String**: Length and pattern validation
- **DateTime**: Format validation
- **Boolean**: Type validation
- **Float**: Range validation

### 3. Service Client (`src/framework/service_client.py`)

**Purpose**: HTTP client for making requests to microservices with retry logic and error handling.

**Key Features**:
- Support for all HTTP methods (GET, POST, PUT, DELETE)
- Automatic retry with configurable attempts
- Request/response timing
- Header management
- Error handling and reporting

**Configuration**:
- Base URL from environment config
- Timeout settings
- Retry attempts
- Default headers (authentication, content-type)

### 4. Test Runner (`src/framework/test_runner.py`)

**Purpose**: Main orchestrator that executes test scenarios and manages test lifecycle.

**Key Features**:
- Loads and validates configurations
- Executes test scenarios sequentially
- Validates responses against expectations
- Generates detailed test results
- Provides colored console output
- Creates HTML reports

**Test Lifecycle**:
1. Load environment and service configurations
2. Initialize service client and parameter validator
3. Execute each test scenario
4. Validate parameters and responses
5. Generate test results and reports

### 5. Test Result (`src/framework/test_runner.py`)

**Purpose**: Represents the result of a single test scenario execution.

**States**:
- **PENDING**: Test not yet started
- **RUNNING**: Test currently executing
- **PASSED**: Test completed successfully
- **FAILED**: Test failed validation or execution
- **SKIPPED**: Test was skipped

**Data Captured**:
- Execution timing (start/end times, response time)
- Expected vs actual status codes
- Expected vs actual responses
- Validation errors
- Error messages

## Configuration Architecture

### Environment Configuration Structure

```yaml
environments:
  environment_name:
    name: "Display Name"
    base_url: "https://api.example.com"
    timeout: 30
    retry_attempts: 3
    headers:
      Content-Type: "application/json"
      Authorization: "Bearer token"
```

### Service Configuration Structure

```yaml
service:
  name: "Service Name"
  description: "Service description"
  endpoint: "/api/endpoint"
  method: "HTTP_METHOD"

parameters:
  ParameterName:
    type: "parameter_type"
    required: boolean
    description: "Parameter description"
    constraints:
      # Type-specific constraints
    example: "Example value"

test_scenarios:
  - name: "Scenario Name"
    description: "Scenario description"
    parameters:
      ParameterName: value
    expected_status: 200
    expected_response:
      key: value
```

## Extension Points

### 1. Adding New Parameter Types

To add a new parameter type:

1. Update `ParameterValidator._validate_type()` method
2. Add type-specific validation in `ParameterValidator._validate_*_constraints()`
3. Update documentation

### 2. Adding New Service Clients

For complex services, create specialized clients:

```python
# src/services/your_service/client.py
from ...framework.service_client import ServiceClient

class YourServiceClient(ServiceClient):
    def your_service_method(self, params):
        # Service-specific logic
        return self.make_request(endpoint, method, params)
```

### 3. Adding New Report Formats

To add new report formats:

1. Extend `TestRunner` class
2. Add new report generation methods
3. Update CLI interface to support new format

### 4. Adding New Validation Rules

To add custom validation rules:

1. Extend `ParameterValidator` class
2. Add new constraint types
3. Update configuration schema

## Design Patterns Used

### 1. Strategy Pattern
- Different validation strategies for different parameter types
- Different report generation strategies

### 2. Factory Pattern
- Service client creation based on configuration
- Test result creation

### 3. Template Method Pattern
- Test execution workflow in TestRunner
- Report generation process

### 4. Observer Pattern
- Test progress reporting
- Result collection

## Error Handling Strategy

### 1. Configuration Errors
- File not found errors
- YAML parsing errors
- Invalid configuration structure

### 2. Validation Errors
- Parameter type mismatches
- Constraint violations
- Missing required parameters

### 3. Network Errors
- Connection timeouts
- HTTP errors
- Service unavailability

### 4. Test Execution Errors
- Unexpected exceptions
- Response parsing errors
- Assertion failures

## Performance Considerations

### 1. Configuration Caching
- Service configurations are cached after first load
- Environment configurations loaded once at startup

### 2. Parallel Execution
- Framework designed for sequential execution for simplicity
- Can be extended for parallel test execution

### 3. Memory Management
- Test results stored in memory during execution
- Large responses handled efficiently

### 4. Network Optimization
- Connection reuse through session management
- Configurable timeouts and retries

## Security Considerations

### 1. Authentication
- Support for various authentication methods via headers
- Token-based authentication
- API key support

### 2. Data Protection
- Sensitive data in environment variables
- No logging of sensitive information
- Secure configuration file handling

### 3. Network Security
- HTTPS support
- Certificate validation
- Secure header handling

## Testing Strategy

### 1. Unit Tests
- Individual component testing
- Mock external dependencies
- Configuration validation testing

### 2. Integration Tests
- End-to-end test execution
- Real service interaction
- Configuration integration

### 3. Mock Services
- Local mock server for development
- Predictable test responses
- Isolated testing environment

## Future Enhancements

### 1. Parallel Test Execution
- Concurrent test scenario execution
- Thread-safe result collection
- Performance improvements

### 2. Advanced Reporting
- Real-time test progress
- Interactive HTML reports
- Integration with CI/CD systems

### 3. Test Data Management
- Dynamic test data generation
- Data-driven testing
- Test data templates

### 4. Plugin Architecture
- Custom validation plugins
- Report format plugins
- Service client plugins

### 5. Web Interface
- Browser-based test execution
- Real-time monitoring
- Configuration management UI
