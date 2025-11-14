#!/usr/bin/env python3
"""
Simple Twitch Chat Scraper - No External Dependencies

A simple version of the Twitch chat scraper that doesn't require external dependencies.
Uses only Python standard library.
"""

import asyncio
import logging
import signal
import sys
import socket
import re
from datetime import datetime
from typing import Dict, Any, Optional, Callable

from config import SimpleConfig
from logger import SimpleLogger


class SimpleTwitchIRC:
    """Simple Twitch IRC client using only standard library."""
    
    def __init__(self, username: str, token: str, server: str = "irc.chat.twitch.tv", port: int = 6667):
        """Initialize the IRC client."""
        self.username = username.lower()
        self.token = token
        self.server = server
        self.port = port
        
        self.reader: Optional[asyncio.StreamReader] = None
        self.writer: Optional[asyncio.StreamWriter] = None
        self.connected = False
        self.running = False
        
        # Callbacks
        self.on_message: Optional[Callable] = None
        self.on_connect: Optional[Callable] = None
        self.on_disconnect: Optional[Callable] = None
        
        # Setup logging
        self.logger = logging.getLogger(__name__)
        
        # Message parsing regex patterns
        self.privmsg_pattern = re.compile(
            r"^:(\w+)!\w+@\w+\.tmi\.twitch\.tv PRIVMSG #(\w+) :(.+)$"
        )
    
    async def connect(self) -> bool:
        """Connect to the Twitch IRC server."""
        try:
            self.logger.info(f"Connecting to {self.server}:{self.port}")
            
            # Establish connection
            self.reader, self.writer = await asyncio.open_connection(
                self.server, self.port
            )
            
            # Authenticate
            await self._send(f"PASS {self.token}")
            await self._send(f"NICK {self.username}")
            
            self.connected = True
            self.logger.info("Connected to Twitch IRC")
            
            if self.on_connect:
                await self.on_connect()
            
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to connect: {e}")
            return False
    
    async def join_channel(self, channel: str):
        """Join a specific channel."""
        if not self.connected:
            raise RuntimeError("Not connected to IRC server")
        
        # Ensure channel has # prefix
        if not channel.startswith("#"):
            channel = f"#{channel}"
        
        await self._send(f"JOIN {channel}")
        self.logger.info(f"Joined channel: {channel}")
    
    async def disconnect(self):
        """Disconnect from the IRC server."""
        if self.writer:
            try:
                await self._send("QUIT")
                self.writer.close()
                await self.writer.wait_closed()
            except Exception as e:
                self.logger.warning(f"Error during disconnect: {e}")
            finally:
                self.connected = False
                self.running = False
                
                if self.on_disconnect:
                    await self.on_disconnect()
                
                self.logger.info("Disconnected from Twitch IRC")
    
    async def listen(self):
        """Listen for incoming messages."""
        if not self.connected:
            raise RuntimeError("Not connected to IRC server")
        
        self.running = True
        self.logger.info("Started listening for messages")
        
        try:
            while self.running:
                try:
                    # Read line from IRC server
                    line = await asyncio.wait_for(
                        self.reader.readline(), timeout=300.0  # 5 minute timeout
                    )
                    
                    if not line:
                        self.logger.warning("No data received, connection may be closed")
                        break
                    
                    line = line.decode("utf-8", errors="ignore").strip()
                    
                    if line:
                        await self._handle_message(line)
                
                except asyncio.TimeoutError:
                    self.logger.warning("No data received in 5 minutes, sending PING")
                    await self._send("PING :tmi.twitch.tv")
                    
                except Exception as e:
                    self.logger.error(f"Error while listening: {e}")
                    break
        
        except Exception as e:
            self.logger.error(f"Fatal error in listen loop: {e}")
        
        finally:
            self.running = False
    
    async def _send(self, message: str):
        """Send a message to the IRC server."""
        if not self.writer:
            raise RuntimeError("No connection available")
        
        self.logger.debug(f"Sending: {message}")
        self.writer.write(f"{message}\r\n".encode("utf-8"))
        await self.writer.drain()
    
    async def _handle_message(self, line: str):
        """Handle incoming IRC messages."""
        self.logger.debug(f"Received: {line}")
        
        # Handle PING messages
        if line.startswith("PING"):
            pong_message = line.replace("PING", "PONG")
            await self._send(pong_message)
            return
        
        # Parse PRIVMSG (chat messages)
        match = self.privmsg_pattern.match(line)
        if match and self.on_message:
            username, channel, message = match.groups()
            
            # Create message data
            message_data = {
                "timestamp": datetime.now().isoformat(),
                "username": username,
                "message": message,
                "channel": channel,
                "raw": line
            }
            
            await self.on_message(message_data)


class SimpleTwitchScraper:
    """Simple Twitch chat scraper."""
    
    def __init__(self):
        """Initialize the scraper."""
        self.config: SimpleConfig = None
        self.irc_client: SimpleTwitchIRC = None
        self.message_logger: SimpleLogger = None
        self.running = False
        
        # Setup logging
        self.logger = logging.getLogger(__name__)
        
    async def initialize(self):
        """Initialize all components."""
        try:
            # Load configuration
            self.config = SimpleConfig()
            
            # Setup logging
            logging.basicConfig(
                level=self.config.get_log_level(),
                format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
                handlers=[
                    logging.StreamHandler(sys.stdout),
                    logging.FileHandler('scraper.log')
                ]
            )
            
            # Initialize message logger
            self.message_logger = SimpleLogger(
                log_file=self.config.log_file,
                console_output=True
            )
            
            # Initialize IRC client
            self.irc_client = SimpleTwitchIRC(
                username=self.config.twitch_username,
                token=self.config.twitch_token,
                server=self.config.irc_server,
                port=self.config.irc_port
            )
            
            # Set up callbacks
            self.irc_client.on_message = self._on_message
            self.irc_client.on_connect = self._on_connect
            self.irc_client.on_disconnect = self._on_disconnect
            
            self.logger.info("Scraper initialized successfully")
            
        except Exception as e:
            self.logger.error(f"Failed to initialize scraper: {e}")
            raise
    
    async def start(self):
        """Start the scraper."""
        self.running = True
        
        try:
            # Connect to IRC
            if not await self.irc_client.connect():
                raise RuntimeError("Failed to connect to Twitch IRC")
            
            # Join channel
            await self.irc_client.join_channel(self.config.twitch_channel)
            
            # Log system message
            await self.message_logger.log_system_message(
                f"Started monitoring #{self.config.twitch_channel}"
            )
            
            # Start listening for messages
            await self.irc_client.listen()
            
        except KeyboardInterrupt:
            self.logger.info("Received keyboard interrupt")
        except Exception as e:
            self.logger.error(f"Error in scraper main loop: {e}")
        finally:
            await self.stop()
    
    async def stop(self):
        """Stop the scraper."""
        if self.running:
            self.running = False
            self.logger.info("Stopping scraper...")
            
            # Log final stats
            if self.message_logger:
                stats = self.message_logger.get_stats()
                await self.message_logger.log_system_message(
                    f"Scraper stopped. Messages logged: {stats['messages_logged']}, "
                    f"Uptime: {stats['uptime_seconds']:.1f}s"
                )
            
            # Disconnect from IRC
            if self.irc_client:
                await self.irc_client.disconnect()
            
            self.logger.info("Scraper stopped")
    
    async def _on_message(self, message_data: Dict[str, Any]):
        """Handle incoming chat messages."""
        await self.message_logger.log_message(message_data)
    
    async def _on_connect(self):
        """Handle IRC connection."""
        await self.message_logger.log_system_message("Connected to Twitch IRC")
    
    async def _on_disconnect(self):
        """Handle IRC disconnection."""
        await self.message_logger.log_system_message("Disconnected from Twitch IRC")


async def main():
    """Main entry point."""
    scraper = SimpleTwitchScraper()
    
    try:
        # Initialize and start scraper
        await scraper.initialize()
        print(f"Starting Twitch chat scraper for #{scraper.config.twitch_channel}")
        print("Press Ctrl+C to stop...")
        
        await scraper.start()
        
    except Exception as e:
        print(f"Fatal error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nGoodbye!")
    except Exception as e:
        print(f"Unexpected error: {e}")
        sys.exit(1)