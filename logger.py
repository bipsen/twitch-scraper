"""
Twitch Chat Scraper - Simple Message Logger (No Dependencies)

Handles logging of chat messages without external dependencies.
"""

import json
import logging
import os
from datetime import datetime
from typing import Dict, Any


class SimpleLogger:
    """Simple message logger without external dependencies."""
    
    def __init__(self, log_file: str = "chat_logs.json", console_output: bool = True):
        """Initialize the message logger."""
        self.log_file = log_file
        self.console_output = console_output
        
        # Setup logging
        self.logger = logging.getLogger(__name__)
        
        # Ensure log directory exists
        log_dir = os.path.dirname(log_file) if os.path.dirname(log_file) else '.'
        os.makedirs(log_dir, exist_ok=True)
        
        # Stats tracking
        self.message_count = 0
        self.start_time = datetime.now()
        
        self.logger.info(f"Message logger initialized - logging to {self.log_file}")
    
    async def log_message(self, message_data: Dict[str, Any]):
        """Log a chat message."""
        try:
            # Increment counter
            self.message_count += 1
            
            # Add additional metadata
            log_entry = {
                **message_data,
                "message_id": self.message_count,
                "scraper_timestamp": datetime.now().isoformat()
            }
            
            # Write to file
            await self._write_to_file(log_entry)
            
            # Console output
            if self.console_output:
                self._print_to_console(log_entry)
        
        except Exception as e:
            self.logger.error(f"Failed to log message: {e}")
    
    async def _write_to_file(self, log_entry: Dict[str, Any]):
        """Write log entry to file."""
        try:
            with open(self.log_file, 'a', encoding='utf-8') as f:
                f.write(json.dumps(log_entry, ensure_ascii=False) + '\n')
        
        except Exception as e:
            self.logger.error(f"Failed to write to log file: {e}")
    
    def _print_to_console(self, log_entry: Dict[str, Any]):
        """Print message to console."""
        timestamp = log_entry.get("timestamp", "")
        username = log_entry.get("username", "")
        channel = log_entry.get("channel", "")
        message = log_entry.get("message", "")
        
        # Format timestamp for display
        try:
            dt = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
            time_str = dt.strftime("%H:%M:%S")
        except:
            time_str = timestamp[:8] if timestamp else ""
        
        print(f"[{time_str}] #{channel} {username}: {message}")
    
    async def log_system_message(self, message: str, level: str = "INFO"):
        """Log a system message."""
        system_entry = {
            "timestamp": datetime.now().isoformat(),
            "type": "system",
            "level": level,
            "message": message
        }
        
        await self._write_to_file(system_entry)
        
        if self.console_output:
            print(f"[SYSTEM] {message}")
    
    def get_stats(self) -> Dict[str, Any]:
        """Get logging statistics."""
        uptime = datetime.now() - self.start_time
        
        file_size = 0
        if os.path.exists(self.log_file):
            file_size = os.path.getsize(self.log_file)
        
        return {
            "messages_logged": self.message_count,
            "uptime_seconds": uptime.total_seconds(),
            "start_time": self.start_time.isoformat(),
            "log_file": str(self.log_file),
            "log_file_size": file_size
        }