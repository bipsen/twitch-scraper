"""
Twitch Chat Scraper - Simple Configuration Module (No Dependencies)

Handles loading configuration from environment variables without external dependencies.
"""

import os
import logging


class SimpleConfig:
    """Simple configuration manager for Twitch chat scraper."""
    
    def __init__(self, env_file: str = ".env"):
        """Initialize configuration by loading from .env file manually."""
        self._load_env_file(env_file)
        
        # Twitch credentials
        self.twitch_username = self._get_required("TWITCH_USERNAME")
        self.twitch_token = self._get_required("TWITCH_TOKEN")
        
        # Channel to monitor
        self.twitch_channel = self._get_required("TWITCH_CHANNEL")
        
        # IRC server settings
        self.irc_server = os.getenv("TWITCH_IRC_SERVER", "irc.chat.twitch.tv")
        self.irc_port = int(os.getenv("TWITCH_IRC_PORT", "6667"))
        
        # Logging settings
        self.log_level = os.getenv("LOG_LEVEL", "INFO").upper()
        self.log_file = os.getenv("LOG_FILE", "chat_logs.json")
        
        # Validate configuration
        self._validate()
    
    def _load_env_file(self, env_file: str):
        """Manually load environment variables from .env file."""
        try:
            with open(env_file, 'r') as f:
                for line in f:
                    line = line.strip()
                    if line and not line.startswith('#') and '=' in line:
                        key, value = line.split('=', 1)
                        # Remove quotes if present
                        value = value.strip('\'"')
                        os.environ[key] = value
        except FileNotFoundError:
            print(f"Warning: {env_file} not found, using system environment variables only")
    
    def _get_required(self, key: str) -> str:
        """Get a required environment variable or raise an error."""
        value = os.getenv(key)
        if not value:
            raise ValueError(f"Required environment variable {key} is not set")
        return value
    
    def _validate(self):
        """Validate the configuration values."""
        # Ensure token has oauth: prefix
        if not self.twitch_token.startswith("oauth:"):
            raise ValueError("TWITCH_TOKEN must start with 'oauth:'")
        
        # Ensure channel doesn't have # prefix
        if self.twitch_channel.startswith("#"):
            self.twitch_channel = self.twitch_channel[1:]
        
        # Validate log level
        valid_levels = ["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]
        if self.log_level not in valid_levels:
            raise ValueError(f"LOG_LEVEL must be one of: {', '.join(valid_levels)}")
    
    def get_log_level(self) -> int:
        """Get the numeric log level."""
        return getattr(logging, self.log_level)