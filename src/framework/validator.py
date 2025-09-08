import re
from datetime import datetime
from typing import Any, Dict, List, Optional


class ParameterValidator:
    """Validates service parameters according to defined constraints."""
    
    def __init__(self, parameter_config: Dict[str, Any]):
        self.parameter_config = parameter_config
    
    def validate_parameters(self, parameters: Dict[str, Any]) -> List[str]:
        """
        Validate all parameters and return list of validation errors.
        
        Args:
            parameters: Dictionary of parameter values to validate
            
        Returns:
            List of validation error messages (empty if all valid)
        """
        errors = []
        
        for param_name, param_config in self.parameter_config.items():
            if param_config.get('required', False) and param_name not in parameters:
                errors.append(f"Missing required parameter: {param_name}")
        
        for param_name, param_value in parameters.items():
            if param_name in self.parameter_config:
                param_errors = self._validate_parameter(
                    param_name, param_value, self.parameter_config[param_name]
                )
                errors.extend(param_errors)
            else:
                errors.append(f"Unknown parameter: {param_name}")
        
        return errors
    
    def _validate_parameter(self, name: str, value: Any, config: Dict[str, Any]) -> List[str]:
        """Validate a single parameter against its configuration."""
        errors = []
        param_type = config.get('type', 'string')
        constraints = config.get('constraints', {})
        
        if not self._validate_type(value, param_type):
            errors.append(f"Parameter '{name}' must be of type {param_type}")
            return errors  # Skip further validation if type is wrong
        
        if param_type == 'int':
            errors.extend(self._validate_int_constraints(name, value, constraints))
        elif param_type == 'string':
            errors.extend(self._validate_string_constraints(name, value, constraints))
        elif param_type == 'datetime':
            errors.extend(self._validate_datetime_constraints(name, value, constraints))
        
        return errors
    
    def _validate_type(self, value: Any, expected_type: str) -> bool:
        """Check if value matches expected type."""
        if expected_type == 'int':
            return isinstance(value, int)
        elif expected_type == 'string':
            return isinstance(value, str)
        elif expected_type == 'datetime':
            if isinstance(value, str):
                try:
                    datetime.fromisoformat(value.replace('Z', '+00:00'))
                    return True
                except ValueError:
                    return False
            return isinstance(value, datetime)
        elif expected_type == 'bool':
            return isinstance(value, bool)
        elif expected_type == 'float':
            return isinstance(value, (int, float))
        return True
    
    def _validate_int_constraints(self, name: str, value: int, constraints: Dict[str, Any]) -> List[str]:
        """Validate integer constraints."""
        errors = []
        
        if 'min' in constraints and value < constraints['min']:
            errors.append(f"Parameter '{name}' must be >= {constraints['min']}")
        
        if 'max' in constraints and value > constraints['max']:
            errors.append(f"Parameter '{name}' must be <= {constraints['max']}")
        
        return errors
    
    def _validate_string_constraints(self, name: str, value: str, constraints: Dict[str, Any]) -> List[str]:
        """Validate string constraints."""
        errors = []
        
        if 'min_length' in constraints and len(value) < constraints['min_length']:
            errors.append(f"Parameter '{name}' must be at least {constraints['min_length']} characters")
        
        if 'max_length' in constraints and len(value) > constraints['max_length']:
            errors.append(f"Parameter '{name}' must be at most {constraints['max_length']} characters")
        
        if 'pattern' in constraints:
            pattern = constraints['pattern']
            if not re.match(pattern, value):
                errors.append(f"Parameter '{name}' does not match required pattern")
        
        return errors
    
    def _validate_datetime_constraints(self, name: str, value: str, constraints: Dict[str, Any]) -> List[str]:
        """Validate datetime constraints."""
        errors = []
        
        if 'format' in constraints:
            try:
                datetime.strptime(value, constraints['format'])
            except ValueError:
                errors.append(f"Parameter '{name}' must be in format {constraints['format']}")
        
        return errors
