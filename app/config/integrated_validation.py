"""
Comprehensive Configuration Validation for DocIQ-Crawling Integration

Provides validation for environment variables, database connections,
and system configuration with detailed error reporting.
"""

import os
import asyncio
import logging
from typing import Dict, Any, List, Optional, Tuple
from pathlib import Path
from datetime import datetime
import json
import re
from dataclasses import dataclass, field
from enum import Enum

from app.config.settings import IntegratedSystemSettings, LLMProvider, EmbeddingProvider, AuthenticationMethod
from app.utils.logger import get_logger

logger = get_logger(__name__)


class ValidationSeverity(str, Enum):
    """Validation message severity levels"""
    ERROR = "error"
    WARNING = "warning"
    INFO = "info"


@dataclass
class ValidationMessage:
    """Individual validation message"""
    severity: ValidationSeverity
    category: str
    field: str
    message: str
    suggestion: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "severity": self.severity,
            "category": self.category,
            "field": self.field,
            "message": self.message,
            "suggestion": self.suggestion
        }


@dataclass
class ValidationResult:
    """Comprehensive validation result"""
    is_valid: bool = True
    messages: List[ValidationMessage] = field(default_factory=list)
    missing_required: List[str] = field(default_factory=list)
    invalid_values: List[str] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)
    suggestions: List[str] = field(default_factory=list)
    
    def add_error(self, category: str, field: str, message: str, suggestion: str = None):
        """Add error message"""
        self.is_valid = False
        self.messages.append(ValidationMessage(
            ValidationSeverity.ERROR, category, field, message, suggestion
        ))
        self.invalid_values.append(field)
    
    def add_warning(self, category: str, field: str, message: str, suggestion: str = None):
        """Add warning message"""
        self.messages.append(ValidationMessage(
            ValidationSeverity.WARNING, category, field, message, suggestion
        ))
        self.warnings.append(message)
    
    def add_info(self, category: str, field: str, message: str, suggestion: str = None):
        """Add info message"""
        self.messages.append(ValidationMessage(
            ValidationSeverity.INFO, category, field, message, suggestion
        ))
    
    def add_missing_required(self, field: str, env_var: str, description: str = None):
        """Add missing required field"""
        self.is_valid = False
        self.missing_required.append(env_var)
        suggestion = f"Set environment variable {env_var}"
        if description:
            suggestion += f" ({description})"
        
        self.add_error(
            "required", field, 
            f"Required environment variable {env_var} is not set",
            suggestion
        )
    
    def get_errors(self) -> List[ValidationMessage]:
        """Get all error messages"""
        return [msg for msg in self.messages if msg.severity == ValidationSeverity.ERROR]
    
    def get_warnings(self) -> List[ValidationMessage]:
        """Get all warning messages"""
        return [msg for msg in self.messages if msg.severity == ValidationSeverity.WARNING]
    
    def get_info(self) -> List[ValidationMessage]:
        """Get all info messages"""
        return [msg for msg in self.messages if msg.severity == ValidationSeverity.INFO]
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for API responses"""
        return {
            "is_valid": self.is_valid,
            "summary": {
                "total_messages": len(self.messages),
                "errors": len(self.get_errors()),
                "warnings": len(self.get_warnings()),
                "info": len(self.get_info()),
                "missing_required": len(self.missing_required),
                "invalid_values": len(self.invalid_values)
            },
            "missing_required": self.missing_required,
            "invalid_values": self.invalid_values,
            "messages": [msg.to_dict() for msg in self.messages],
            "validation_timestamp": datetime.utcnow().isoformat()
        }


class ConfigurationValidator:
    """
    Comprehensive configuration validator for the integrated system.
    Validates environment variables, database connections, and system configuration.
    """
    
    def __init__(self):
        self.validation_rules = self._load_validation_rules()
        logger.info("Configuration validator initialized")
    
    def _load_validation_rules(self) -> Dict[str, Any]:
        """Load validation rules for different configuration categories"""
        return {
            "required_env_vars": {
                # Database Configuration
                "MONGODB_URL": {
                    "description": "MongoDB connection URL",
                    "pattern": r"^mongodb(\+srv)?://.*",
                    "example": "mongodb://localhost:27017"
                },
                "MONGODB_DATABASE": {
                    "description": "MongoDB database name",
                    "pattern": r"^[a-zA-Z][a-zA-Z0-9_-]*$",
                    "example": "dociq_crawling_integration"
                },
                "CHROMADB_HOST": {
                    "description": "ChromaDB server host",
                    "pattern": r"^[a-zA-Z0-9.-]+$",
                    "example": "localhost"
                },
                "CHROMADB_PORT": {
                    "description": "ChromaDB server port",
                    "type": "int",
                    "min": 1,
                    "max": 65535,
                    "example": "8000"
                },
                "CHROMADB_PERSIST_DIRECTORY": {
                    "description": "ChromaDB persistence directory",
                    "type": "path",
                    "must_be_writable": True,
                    "example": "/app/data/chromadb"
                },
                
                # LLM Configuration
                "LLM_PROVIDER": {
                    "description": "LLM provider",
                    "choices": [provider.value for provider in LLMProvider],
                    "example": "openai"
                },
                "LLM_MODEL": {
                    "description": "LLM model name",
                    "example": "gpt-4"
                },
                "LLM_API_KEY": {
                    "description": "LLM API key",
                    "type": "secret",
                    "min_length": 10,
                    "example": "sk-..."
                },
                
                # Embedding Configuration
                "EMBEDDING_PROVIDER": {
                    "description": "Embedding provider",
                    "choices": [provider.value for provider in EmbeddingProvider],
                    "example": "openai"
                },
                "EMBEDDING_MODEL": {
                    "description": "Embedding model name",
                    "example": "text-embedding-ada-002"
                },
                "EMBEDDING_API_KEY": {
                    "description": "Embedding API key",
                    "type": "secret",
                    "min_length": 10,
                    "example": "sk-..."
                },
                
                # Storage Configuration
                "UPLOAD_PATH": {
                    "description": "Upload directory path",
                    "type": "path",
                    "must_be_writable": True,
                    "example": "/app/uploads"
                },
                "RAW_FILES_PATH": {
                    "description": "Raw files directory path",
                    "type": "path",
                    "must_be_writable": True,
                    "example": "/app/downloads/raw"
                },
                "PROCESSED_FILES_PATH": {
                    "description": "Processed files directory path",
                    "type": "path",
                    "must_be_writable": True,
                    "example": "/app/downloads/processed"
                },
                
                # Security Configuration
                "SECRET_KEY": {
                    "description": "Secret key for security",
                    "type": "secret",
                    "min_length": 32,
                    "example": "your-very-secure-secret-key-here"
                }
            },
            
            "optional_env_vars": {
                "DEBUG": {"type": "bool", "default": "false"},
                "API_HOST": {"default": "0.0.0.0"},
                "API_PORT": {"type": "int", "default": "8000"},
                "LOG_LEVEL": {"choices": ["DEBUG", "INFO", "WARNING", "ERROR"], "default": "INFO"},
                "MAX_CONCURRENT_JOBS": {"type": "int", "min": 1, "max": 50, "default": "5"},
                "MAX_FILE_SIZE_MB": {"type": "int", "min": 1, "max": 1000, "default": "100"},
                "CHUNK_SIZE": {"type": "int", "min": 100, "max": 8000, "default": "1000"},
                "CHUNK_OVERLAP": {"type": "int", "min": 0, "default": "200"}
            },
            
            "environment_specific": {
                "production": {
                    "required_overrides": {
                        "DEBUG": "false",
                        "SECRET_KEY": {"not_default": True}
                    },
                    "warnings": {
                        "API_HOST": {"value": "0.0.0.0", "message": "Consider restricting API host in production"}
                    }
                },
                "development": {
                    "allowed_defaults": ["SECRET_KEY"],
                    "info": {
                        "DEBUG": {"value": "true", "message": "Debug mode enabled for development"}
                    }
                }
            }
        }
    
    async def validate_configuration(self, config: Optional[IntegratedSystemSettings] = None) -> ValidationResult:
        """
        Perform comprehensive configuration validation.
        
        Args:
            config: Optional settings instance to validate. If None, creates new instance.
            
        Returns:
            ValidationResult with detailed validation information
        """
        result = ValidationResult()
        
        try:
            logger.info("Starting comprehensive configuration validation...")
            
            # Validate environment variables only if no config is provided
            if config is None:
                env_validation = self._validate_environment_variables()
                result.messages.extend(env_validation.messages)
                result.missing_required.extend(env_validation.missing_required)
                result.invalid_values.extend(env_validation.invalid_values)
                
                if not env_validation.is_valid:
                    result.is_valid = False
                    logger.error("Environment variable validation failed")
                    return result
            
            # Try to create settings instance if not provided
            if config is None:
                try:
                    config = IntegratedSystemSettings()
                    result.add_info("config", "settings", "Configuration loaded successfully")
                except Exception as e:
                    result.add_error("config", "settings", f"Failed to load configuration: {str(e)}")
                    return result
            
            # Validate configuration values
            config_validation = self._validate_configuration_values(config)
            result.messages.extend(config_validation.messages)
            if not config_validation.is_valid:
                result.is_valid = False
            
            # Validate directory permissions
            directory_validation = await self._validate_directories(config)
            result.messages.extend(directory_validation.messages)
            if not directory_validation.is_valid:
                result.is_valid = False
            
            # Validate database connectivity
            db_validation = await self._validate_database_connectivity(config)
            result.messages.extend(db_validation.messages)
            if not db_validation.is_valid:
                result.is_valid = False
            
            # Environment-specific validation
            env_specific_validation = self._validate_environment_specific(config)
            result.messages.extend(env_specific_validation.messages)
            
            # Generate recommendations
            recommendations = self._generate_recommendations(config, result)
            result.suggestions.extend(recommendations)
            
            # Log validation summary
            self._log_validation_summary(result)
            
            return result
            
        except Exception as e:
            logger.error(f"Configuration validation failed with exception: {str(e)}")
            result.add_error("system", "validation", f"Validation system error: {str(e)}")
            result.is_valid = False
            return result
    
    def _validate_environment_variables(self) -> ValidationResult:
        """Validate environment variables against rules"""
        result = ValidationResult()
        
        # Check required environment variables
        for env_var, rules in self.validation_rules["required_env_vars"].items():
            value = os.getenv(env_var)
            
            # Skip validation if we're validating a loaded config (environment variables are already processed)
            if not value:
                # Only add as missing if this is a standalone environment validation
                # When validating a loaded config, the settings validation will catch missing values
                continue
            
            # Validate value format
            if "pattern" in rules:
                if not re.match(rules["pattern"], value):
                    result.add_error(
                        "format", env_var.lower(),
                        f"{env_var} format is invalid",
                        f"Expected pattern: {rules['pattern']}, Example: {rules.get('example', 'N/A')}"
                    )
            
            # Validate choices
            if "choices" in rules:
                if value not in rules["choices"]:
                    result.add_error(
                        "value", env_var.lower(),
                        f"{env_var} has invalid value: {value}",
                        f"Valid choices: {', '.join(rules['choices'])}"
                    )
            
            # Validate type
            if rules.get("type") == "int":
                try:
                    int_value = int(value)
                    if "min" in rules and int_value < rules["min"]:
                        result.add_error(
                            "range", env_var.lower(),
                            f"{env_var} value {int_value} is below minimum {rules['min']}"
                        )
                    if "max" in rules and int_value > rules["max"]:
                        result.add_error(
                            "range", env_var.lower(),
                            f"{env_var} value {int_value} is above maximum {rules['max']}"
                        )
                except ValueError:
                    result.add_error(
                        "type", env_var.lower(),
                        f"{env_var} must be an integer, got: {value}"
                    )
            
            # Validate secret fields
            if rules.get("type") == "secret":
                if "min_length" in rules and len(value) < rules["min_length"]:
                    result.add_error(
                        "security", env_var.lower(),
                        f"{env_var} is too short (minimum {rules['min_length']} characters)"
                    )
                
                # Check for common insecure values
                insecure_values = [
                    "your-api-key-here", "placeholder", "changeme", "secret",
                    "password", "key", "token", "default"
                ]
                if value.lower() in insecure_values:
                    result.add_error(
                        "security", env_var.lower(),
                        f"{env_var} appears to be a placeholder value",
                        "Use a real API key or secret"
                    )
        
        # Check optional environment variables
        for env_var, rules in self.validation_rules["optional_env_vars"].items():
            value = os.getenv(env_var)
            
            if value:
                # Validate type if specified
                if rules.get("type") == "int":
                    try:
                        int_value = int(value)
                        if "min" in rules and int_value < rules["min"]:
                            result.add_warning(
                                "range", env_var.lower(),
                                f"{env_var} value {int_value} is below recommended minimum {rules['min']}"
                            )
                        if "max" in rules and int_value > rules["max"]:
                            result.add_warning(
                                "range", env_var.lower(),
                                f"{env_var} value {int_value} is above recommended maximum {rules['max']}"
                            )
                    except ValueError:
                        result.add_error(
                            "type", env_var.lower(),
                            f"{env_var} must be an integer, got: {value}"
                        )
                
                # Validate choices
                if "choices" in rules and value not in rules["choices"]:
                    result.add_warning(
                        "value", env_var.lower(),
                        f"{env_var} has non-standard value: {value}",
                        f"Recommended choices: {', '.join(rules['choices'])}"
                    )
            else:
                # Use default if available
                if "default" in rules:
                    result.add_info(
                        "default", env_var.lower(),
                        f"{env_var} not set, using default: {rules['default']}"
                    )
        
        return result
    
    def _validate_configuration_values(self, config: IntegratedSystemSettings) -> ValidationResult:
        """Validate configuration values for consistency and best practices"""
        result = ValidationResult()
        
        # Validate chunk size and overlap relationship
        if config.chunk_overlap >= config.chunk_size:
            result.add_error(
                "consistency", "chunk_overlap",
                f"Chunk overlap ({config.chunk_overlap}) must be less than chunk size ({config.chunk_size})"
            )
        
        # Validate MongoDB connection pool settings
        if config.mongodb_min_connections > config.mongodb_max_connections:
            result.add_error(
                "consistency", "mongodb_min_connections",
                f"Min connections ({config.mongodb_min_connections}) cannot exceed max connections ({config.mongodb_max_connections})"
            )
        
        # Validate processing limits
        if config.max_concurrent_jobs > 20:
            result.add_warning(
                "performance", "max_concurrent_jobs",
                f"High concurrent jobs limit ({config.max_concurrent_jobs}) may impact system performance"
            )
        
        if config.max_file_size_mb > 500:
            result.add_warning(
                "performance", "max_file_size_mb",
                f"Large file size limit ({config.max_file_size_mb}MB) may cause memory issues"
            )
        
        # Validate timeout settings
        if config.processing_timeout < 300:
            result.add_warning(
                "timeout", "processing_timeout",
                f"Short processing timeout ({config.processing_timeout}s) may cause premature failures"
            )
        
        if config.llm_timeout < 60:
            result.add_warning(
                "timeout", "llm_timeout",
                f"Short LLM timeout ({config.llm_timeout}s) may cause API failures"
            )
        
        # Validate API configuration
        if config.api_port < 1024 and os.getuid() != 0:
            result.add_warning(
                "security", "api_port",
                f"Port {config.api_port} requires root privileges on Unix systems"
            )
        
        # Validate CORS configuration
        if "*" in config.get_cors_origins() and str(config.environment) == "production":
            result.add_warning(
                "security", "cors_origins",
                "Wildcard CORS origins (*) not recommended for production",
                "Specify exact origins for better security"
            )
        
        return result
    
    async def _validate_directories(self, config: IntegratedSystemSettings) -> ValidationResult:
        """Validate directory permissions and accessibility"""
        result = ValidationResult()
        
        directories_to_check = [
            ("upload_path", config.upload_path, True),
            ("raw_files_path", config.raw_files_path, True),
            ("processed_files_path", config.processed_files_path, True),
            ("failed_files_path", config.failed_files_path, True),
            ("metadata_path", config.metadata_path, True),
            ("backup_path", config.backup_path, True),
            ("temp_path", config.temp_path, True),
            ("chromadb_persist_directory", config.chromadb_persist_directory, True)
        ]
        
        for field_name, directory_path, must_be_writable in directories_to_check:
            try:
                path = Path(directory_path)
                
                # Check if directory exists or can be created
                if not path.exists():
                    try:
                        path.mkdir(parents=True, exist_ok=True)
                        result.add_info(
                            "directory", field_name,
                            f"Created directory: {directory_path}"
                        )
                    except Exception as e:
                        result.add_error(
                            "directory", field_name,
                            f"Cannot create directory {directory_path}: {str(e)}"
                        )
                        continue
                
                # Check if it's actually a directory
                if not path.is_dir():
                    result.add_error(
                        "directory", field_name,
                        f"Path {directory_path} exists but is not a directory"
                    )
                    continue
                
                # Check read permissions
                if not os.access(directory_path, os.R_OK):
                    result.add_error(
                        "permissions", field_name,
                        f"Directory {directory_path} is not readable"
                    )
                
                # Check write permissions if required
                if must_be_writable and not os.access(directory_path, os.W_OK):
                    result.add_error(
                        "permissions", field_name,
                        f"Directory {directory_path} is not writable"
                    )
                
                # Test actual write capability
                if must_be_writable:
                    test_file = path / f".test_write_{datetime.now().timestamp()}"
                    try:
                        test_file.write_text("test")
                        test_file.unlink()
                        result.add_info(
                            "permissions", field_name,
                            f"Directory {directory_path} is writable"
                        )
                    except Exception as e:
                        result.add_error(
                            "permissions", field_name,
                            f"Cannot write to directory {directory_path}: {str(e)}"
                        )
                
            except Exception as e:
                result.add_error(
                    "directory", field_name,
                    f"Error validating directory {directory_path}: {str(e)}"
                )
        
        return result
    
    async def _validate_database_connectivity(self, config: IntegratedSystemSettings) -> ValidationResult:
        """Validate database connectivity (basic checks only)"""
        result = ValidationResult()
        
        # MongoDB URL validation
        try:
            from urllib.parse import urlparse
            parsed = urlparse(config.mongodb_url)
            
            if not parsed.scheme.startswith('mongodb'):
                result.add_error(
                    "database", "mongodb_url",
                    "MongoDB URL must start with 'mongodb://' or 'mongodb+srv://'"
                )
            
            if not parsed.netloc:
                result.add_error(
                    "database", "mongodb_url",
                    "MongoDB URL must include host information"
                )
            
            result.add_info(
                "database", "mongodb_url",
                f"MongoDB URL format is valid: {parsed.scheme}://{parsed.netloc}"
            )
            
        except Exception as e:
            result.add_error(
                "database", "mongodb_url",
                f"Invalid MongoDB URL format: {str(e)}"
            )
        
        # ChromaDB configuration validation
        if config.chromadb_host and config.chromadb_port:
            result.add_info(
                "database", "chromadb",
                f"ChromaDB configuration: {config.chromadb_host}:{config.chromadb_port}"
            )
        
        # Note: Actual connectivity testing is done by DatabaseManager
        result.add_info(
            "database", "connectivity",
            "Database connectivity will be tested during initialization"
        )
        
        return result
    
    def _validate_environment_specific(self, config: IntegratedSystemSettings) -> ValidationResult:
        """Validate environment-specific configuration"""
        result = ValidationResult()
        
        env_rules = self.validation_rules["environment_specific"].get(str(config.environment), {})
        
        # Check required overrides for environment
        for field, requirements in env_rules.get("required_overrides", {}).items():
            env_value = os.getenv(field)
            
            if isinstance(requirements, dict):
                if requirements.get("not_default") and env_value in ["your-secret-key-here", "changeme", "default"]:
                    result.add_error(
                        "environment", field.lower(),
                        f"{field} must not use default value in {config.environment} environment"
                    )
            else:
                if env_value != requirements:
                    result.add_error(
                        "environment", field.lower(),
                        f"{field} must be set to '{requirements}' in {config.environment} environment"
                    )
        
        # Check warnings for environment
        for field, warning_info in env_rules.get("warnings", {}).items():
            env_value = os.getenv(field)
            if env_value == warning_info["value"]:
                result.add_warning(
                    "environment", field.lower(),
                    warning_info["message"]
                )
        
        # Add info messages for environment
        for field, info in env_rules.get("info", {}).items():
            env_value = os.getenv(field)
            if env_value == info["value"]:
                result.add_info(
                    "environment", field.lower(),
                    info["message"]
                )
        
        return result
    
    def _generate_recommendations(self, config: IntegratedSystemSettings, result: ValidationResult) -> List[str]:
        """Generate configuration recommendations based on validation results"""
        recommendations = []
        
        # Performance recommendations
        if config.max_concurrent_jobs < 3:
            recommendations.append("Consider increasing MAX_CONCURRENT_JOBS for better throughput")
        
        if config.chunk_size < 500:
            recommendations.append("Consider increasing CHUNK_SIZE for better embedding quality")
        
        # Security recommendations
        if str(config.environment) == "production":
            if config.debug:
                recommendations.append("Disable DEBUG mode in production")
            
            if config.authentication_method == AuthenticationMethod.NONE:
                recommendations.append("Enable authentication for production deployment")
        
        # Storage recommendations
        total_storage_paths = len([
            config.upload_path, config.raw_files_path, config.processed_files_path,
            config.backup_path, config.chromadb_persist_directory
        ])
        
        if total_storage_paths > 3:
            recommendations.append("Consider consolidating storage paths for easier management")
        
        # Monitoring recommendations
        if not config.enable_monitoring:
            recommendations.append("Enable monitoring for production systems")
        
        return recommendations
    
    def _log_validation_summary(self, result: ValidationResult):
        """Log validation summary"""
        if result.is_valid:
            logger.info(f"Configuration validation passed with {len(result.get_warnings())} warnings")
        else:
            logger.error(f"Configuration validation failed with {len(result.get_errors())} errors")
        
        # Log errors
        for error in result.get_errors():
            logger.error(f"Config Error [{error.category}]: {error.message}")
        
        # Log warnings
        for warning in result.get_warnings():
            logger.warning(f"Config Warning [{warning.category}]: {warning.message}")
    
    def generate_env_template(self, include_examples: bool = True) -> str:
        """Generate .env template with all required and optional variables"""
        template_lines = [
            "# DocIQ-Crawling Integration System Configuration",
            "# Generated environment template",
            f"# Generated on: {datetime.utcnow().isoformat()}",
            "",
            "# ========== Required Configuration ==========",
            ""
        ]
        
        # Add required variables
        for env_var, rules in self.validation_rules["required_env_vars"].items():
            template_lines.append(f"# {rules.get('description', 'No description')}")
            if include_examples and "example" in rules:
                template_lines.append(f"# Example: {rules['example']}")
            template_lines.append(f"{env_var}=")
            template_lines.append("")
        
        template_lines.extend([
            "# ========== Optional Configuration ==========",
            ""
        ])
        
        # Add optional variables
        for env_var, rules in self.validation_rules["optional_env_vars"].items():
            template_lines.append(f"# {rules.get('description', 'Optional setting')}")
            if "default" in rules:
                template_lines.append(f"# Default: {rules['default']}")
            if "choices" in rules:
                template_lines.append(f"# Choices: {', '.join(rules['choices'])}")
            template_lines.append(f"#{env_var}={rules.get('default', '')}")
            template_lines.append("")
        
        return "\n".join(template_lines)


# Global validator instance
configuration_validator = ConfigurationValidator()


async def validate_system_configuration(config: Optional[IntegratedSystemSettings] = None) -> ValidationResult:
    """Validate the current system configuration"""
    return await configuration_validator.validate_configuration(config)


def generate_env_template(output_path: str = ".env.template") -> bool:
    """Generate environment template file"""
    try:
        template_content = configuration_validator.generate_env_template()
        
        with open(output_path, 'w') as f:
            f.write(template_content)
        
        logger.info(f"Environment template generated: {output_path}")
        return True
        
    except Exception as e:
        logger.error(f"Failed to generate environment template: {str(e)}")
        return False