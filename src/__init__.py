
<create_file path="/home/ubuntu/microservices-testing-framework/src/framework/__init__.py"/>

<create_file path="/home/ubuntu/microservices-testing-framework/src/framework/config_manager.py">
import yaml
import os
from typing import Dict, Any, Optional


class ConfigManager:
    """Manages configuration loading and environment settings."""
    
    def __init__(self, config_dir: str = "config"):
        self.config_dir = config_dir
        self.environments = {}
        self.services = {}
        self._load_environments()
    
    def _load_environments(self) -> None:
        """Load environment configurations from YAML file."""
        env_file = os.path.join(self.config_dir, "environments.yaml")
        try:
            with open(env_file, 'r') as f:
                config = yaml.safe_load(f)
                self.environments = config.get('environments', {})
                self.default_environment = config.get('default_environment', 'dev')
        except FileNotFoundError:
            raise FileNotFoundError(f"Environment configuration file not found: {env_file}")
        except yaml.YAMLError as e:
            raise ValueError(f"Invalid YAML in environment configuration: {e}")
    
    def get_environment_config(self, environment: str) -> Dict[str, Any]:
        """Get configuration for a specific environment."""
        if environment not in self.environments:
            available = list(self.environments.keys())
            raise ValueError(f"Environment '{environment}' not found. Available: {available}")
        return self.environments[environment]
    
    def load_service_config(self, service_name: str) -> Dict[str, Any]:
        """Load configuration for a specific service."""
        if service_name in self.services:
            return self.services[service_name]
        
        service_file = os.path.join(self.config_dir, "services", f"{service_name}.yaml")
        try:
            with open(service_file, 'r') as f:
                config = yaml.safe_load(f)
                self.services[service_name] = config
                return config
        except FileNotFoundError:
            raise FileNotFoundError(f"Service configuration file not found: {service_file}")
        except yaml.YAMLError as e:
            raise ValueError(f"Invalid YAML in service configuration: {e}")
    
    def get_available_environments(self) -> list:
        """Get list of available environments."""
        return list(self.environments.keys())
    
    def get_available_services(self) -> list:
        """Get list of available services."""
        services_dir = os.path.join(self.config_dir, "services")
        if not os.path.exists(services_dir):
            return []
        
        services = []
        for file in os.listdir(services_dir):
            if file.endswith('.yaml') or file.endswith('.yml'):
                services.append(file.replace('.yaml', '').replace('.yml', ''))
        return services
