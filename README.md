# Twitch Chat Scraper

A headless Python-based Twitch chat scraper inspired by [Chatty](https://github.com/chatty/chatty). Connects to Twitch IRC servers and logs all chat messages with timestamps in JSON format.

## Features

- ✅ **Headless Operation**: No GUI, perfect for servers and automation
- ✅ **Real-time Chat Logging**: Captures messages as they happen
- ✅ **JSON Output**: Structured logging with timestamps, usernames, and messages
- ✅ **Simple Configuration**: Environment-based setup with .env file
- ✅ **No External Dependencies**: Simple version uses only Python stdlib
- ✅ **Async-based**: Efficient async/await architecture
- ✅ **Graceful Shutdown**: Handles Ctrl+C cleanly
- ✅ **Statistics Tracking**: Monitor uptime and message counts

## Quick Start

### 1. Get Your OAuth Token

Visit [Twitch Chat OAuth Token Generator](https://twitchapps.com/tmi/):
1. Click "Connect with Twitch"
2. Login with your Twitch account
3. Copy the token (starts with `oauth:`)

### 2. Create Configuration

```bash
cp .env.example .env
```

Edit `.env`:
```
TWITCH_USERNAME=your_username
TWITCH_TOKEN=oauth:your_token_here
TWITCH_CHANNEL=channel_to_monitor
```

### 3. Run the Scraper

**Simple version (no dependencies):**
```bash
python3 simple_scraper.py
```

**Full version with extended features:**
```bash
pip install -r requirements.txt
python3 scraper.py
```

### 4. Check the Logs

Messages are saved to `chat_logs.json`:
```bash
tail -f chat_logs.json | python3 -m json.tool
```

## Configuration Options

### Required
- `TWITCH_USERNAME`: Your Twitch username (lowercase)
- `TWITCH_TOKEN`: OAuth token from step 1 (must include `oauth:` prefix)
- `TWITCH_CHANNEL`: Channel to monitor (without `#`)

### Optional
- `TWITCH_IRC_SERVER`: IRC server (default: `irc.chat.twitch.tv`)
- `TWITCH_IRC_PORT`: IRC port (default: `6667`)
- `LOG_LEVEL`: DEBUG, INFO, WARNING, ERROR, CRITICAL (default: INFO)
- `LOG_FILE`: Output log file (default: `chat_logs.json`)

## Output Format

Messages are logged as JSON, one per line:

```json
{
  "timestamp": "2025-11-14T15:30:45.123456",
  "username": "viewer_name",
  "message": "Hello world!",
  "channel": "channelname",
  "message_id": 1,
  "scraper_timestamp": "2025-11-14T15:30:45.123789"
}
```

System messages are also logged:
```json
{
  "timestamp": "2025-11-14T15:30:45.123456",
  "type": "system",
  "level": "INFO",
  "message": "Connected to Twitch IRC"
}
```

## Usage Examples

### Basic Monitoring
```bash
python3 simple_scraper.py
```

### Monitor Multiple Channels (modify code)
Edit `simple_scraper.py` to join multiple channels:
```python
await self.irc_client.join_channel("channel1")
await self.irc_client.join_channel("channel2")
```

### Process Logs
```bash
# Count messages per user
python3 -c "
import json
users = {}
with open('chat_logs.json') as f:
    for line in f:
        msg = json.loads(line)
        if 'username' in msg:
            users[msg['username']] = users.get(msg['username'], 0) + 1
for user, count in sorted(users.items(), key=lambda x: -x[1])[:10]:
    print(f'{user}: {count}')
"
```

### Real-time Monitoring
```bash
tail -f chat_logs.json | python3 -c "
import sys, json
for line in sys.stdin:
    msg = json.loads(line)
    if 'username' in msg:
        print(f'[{msg[\"timestamp\"][:8]}] {msg[\"username\"]}: {msg[\"message\"]}')
"
```

## Testing

Run the test suite:
```bash
python3 test_setup.py
```

Run the demo:
```bash
python3 demo.py
```

## Project Structure

```
twitch-scraper/
├── simple_scraper.py      # Main scraper (no dependencies)
├── simple_config.py       # Configuration handler
├── simple_logger.py       # Message logging
├── scraper.py            # Full-featured version
├── irc_client.py         # IRC client with async
├── logger.py             # Advanced logging
├── config.py             # Advanced config
├── test_setup.py         # Test suite
├── demo.py               # Demo script
├── .env.example          # Configuration template
├── README.md             # This file
└── requirements.txt      # Optional dependencies
```

## Architecture

The scraper is inspired by Chatty's architecture:

1. **IRC Client** (`SimpleTwitchIRC`): 
   - Handles TCP connection to Twitch IRC servers
   - Parses incoming IRC messages (PRIVMSG format)
   - Sends PING/PONG heartbeat responses
   - Async-based using asyncio

2. **Configuration** (`SimpleConfig`):
   - Loads settings from `.env` file
   - Validates credentials and settings
   - Provides clean API for configuration access

3. **Logger** (`SimpleLogger`):
   - Writes messages to JSON file
   - Tracks statistics (message count, uptime)
   - Console output for real-time monitoring
   - Thread-safe file I/O

4. **Main Application** (`SimpleTwitchScraper`):
   - Orchestrates all components
   - Manages connection lifecycle
   - Handles graceful shutdown

## Advanced Usage

### Running as a Service (systemd)

Create `/etc/systemd/system/twitch-scraper.service`:
```ini
[Unit]
Description=Twitch Chat Scraper
After=network.target

[Service]
Type=simple
User=scraper
WorkingDirectory=/home/scraper/twitch-scraper
ExecStart=/usr/bin/python3 /home/scraper/twitch-scraper/simple_scraper.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

Then:
```bash
sudo systemctl enable twitch-scraper
sudo systemctl start twitch-scraper
sudo systemctl status twitch-scraper
```

### Docker

Create a `Dockerfile`:
```dockerfile
FROM python:3.11-slim

WORKDIR /app
COPY . .

CMD ["python3", "simple_scraper.py"]
```

Build and run:
```bash
docker build -t twitch-scraper .
docker run -e TWITCH_USERNAME=user -e TWITCH_TOKEN=oauth:token -e TWITCH_CHANNEL=channel twitch-scraper
```

## Troubleshooting

### Authentication Failed
- Token expired: Get a new one from https://twitchapps.com/tmi/
- Wrong format: Ensure token starts with `oauth:`
- Wrong username: Use lowercase Twitch username

### No Messages Received
- Check channel name (no `#` prefix)
- Verify you're not banned from the channel
- Check network connectivity
- Enable DEBUG logging: `LOG_LEVEL=DEBUG`

### Connection Drops
- Twitch may close idle connections
- The scraper will attempt to reconnect
- Check `scraper.log` for details

## Performance

- **Memory**: ~10-20MB baseline
- **CPU**: Minimal when idle (async-based)
- **Network**: ~1-5 KB/s depending on chat activity
- **Disk**: ~1 KB per message (JSON format)

## License

MIT License - See LICENSE file

## Contributing

Contributions welcome! The project is designed to be:
- **Simple**: Easy to understand and modify
- **Maintainable**: Clear code structure
- **Extensible**: Add features without breaking changes

## References

- [Chatty Chat Client](https://github.com/chatty/chatty) - Inspiration
- [Twitch IRC Documentation](https://dev.twitch.tv/docs/irc)
- [asyncio Documentation](https://docs.python.org/3/library/asyncio.html)