# Home Assistant MCP Server - Troubleshooting Guide

## Overview

This guide provides comprehensive troubleshooting information for common issues with the Home Assistant MCP Server. Issues are organized by category with step-by-step resolution procedures.

## Quick Diagnostics

### System Health Check

Run the built-in health check to identify issues:

```bash
# Basic health check
python health_check.py

# With detailed output
LOG_LEVEL=DEBUG python health_check.py

# Check specific components
python config_validator.py
python test_connection.py
```

### Log Analysis

Check logs for error patterns:

```bash
# View recent logs
tail -f logs/ha_mcp_server.log

# Search for errors
grep "ERROR" logs/ha_mcp_server.log

# Check VS Code output
# View: Output → GitHub Copilot Chat
```

## Configuration Issues

### Environment Variables

#### Problem: Missing or incorrect environment variables

**Symptoms:**
- "Missing required environment variable" errors
- Authentication failures
- Connection timeouts

**Diagnosis:**
```bash
# Check if .env file exists
ls -la .env

# Verify environment variables
echo $HOMEASSISTANT_URL
echo $HOMEASSISTANT_TOKEN

# Validate .env file format
cat .env
```

**Solutions:**

1. **Create .env file:**
   ```bash
   HOMEASSISTANT_URL=http://homeassistant.local:8123
   HOMEASSISTANT_TOKEN=your_long_lived_access_token_here
   LOG_LEVEL=INFO
   ```

2. **Get long-lived access token:**
   - Go to Home Assistant → Profile → Long-lived access tokens
   - Create new token
   - Copy token to .env file

3. **Verify URL format:**
   - Must include protocol: `http://` or `https://`
   - No trailing slash
   - Correct port (default: 8123)

#### Problem: Environment variables not loaded

**Symptoms:**
- Variables show as empty in logs
- Configuration validation fails

**Diagnosis:**
```bash
# Check if .env is in .gitignore
grep ".env" .gitignore

# Verify file permissions
ls -la .env

# Test variable loading
python -c "import os; from dotenv import load_dotenv; load_dotenv(); print(os.getenv('HOMEASSISTANT_URL'))"
```

**Solutions:**

1. **Ensure .env is not committed:**
   ```bash
   git rm --cached .env
   echo ".env" >> .gitignore
   ```

2. **Check file permissions:**
   ```bash
   chmod 600 .env
   ```

3. **Restart VS Code** after environment changes

### Configuration Validation

#### Problem: Configuration validation fails

**Symptoms:**
- `config_validator.py` returns errors
- Server won't start

**Diagnosis:**
```bash
# Run validator with verbose output
LOG_LEVEL=DEBUG python config_validator.py

# Check network connectivity
curl -I $HOMEASSISTANT_URL/api/

# Test token validity
curl -H "Authorization: Bearer $HOMEASSISTANT_TOKEN" $HOMEASSISTANT_URL/api/
```

**Solutions:**

1. **URL Issues:**
   - Verify Home Assistant is running
   - Check firewall settings
   - Test from different network

2. **Token Issues:**
   - Regenerate long-lived access token
   - Ensure token has necessary permissions
   - Check token expiration

3. **Network Issues:**
   - Test DNS resolution: `nslookup homeassistant.local`
   - Check proxy settings
   - Verify SSL certificates (if using HTTPS)

## Connection Issues

### Home Assistant Connectivity

#### Problem: Cannot connect to Home Assistant

**Symptoms:**
- Connection timeout errors
- Network unreachable errors
- SSL certificate errors

**Diagnosis:**
```bash
# Test basic connectivity
ping homeassistant.local

# Test API endpoint
curl $HOMEASSISTANT_URL/api/

# Test with authentication
curl -H "Authorization: Bearer $HOMEASSISTANT_TOKEN" $HOMEASSISTANT_URL/api/

# Check SSL certificate
openssl s_client -connect homeassistant.local:8123 -servername homeassistant.local
```

**Solutions:**

1. **Network Configuration:**
   ```bash
   # Check if Home Assistant is running
   sudo systemctl status home-assistant

   # Check firewall rules
   sudo ufw status
   sudo iptables -L

   # Test from different location
   telnet homeassistant.local 8123
   ```

2. **SSL/TLS Issues:**
   ```bash
   # Accept self-signed certificates (temporary)
   export REQUESTS_CA_BUNDLE=/dev/null

   # Or add certificate to trust store
   sudo cp ha.crt /usr/local/share/ca-certificates/
   sudo update-ca-certificates
   ```

3. **Proxy Configuration:**
   ```bash
   # Check proxy settings
   echo $http_proxy
   echo $https_proxy

   # Bypass proxy for local addresses
   export no_proxy="localhost,127.0.0.1,homeassistant.local"
   ```

#### Problem: Authentication failures

**Symptoms:**
- 401 Unauthorized errors
- Token rejected

**Diagnosis:**
```bash
# Test token directly
curl -H "Authorization: Bearer $HOMEASSISTANT_TOKEN" $HOMEASSISTANT_URL/api/

# Check token format (should start with ey...)
echo $HOMEASSISTANT_TOKEN | head -c 10

# Verify token in Home Assistant
# Go to Profile → Long-lived access tokens
```

**Solutions:**

1. **Regenerate Token:**
   - Delete old token in Home Assistant
   - Create new long-lived access token
   - Update .env file
   - Restart VS Code

2. **Check Token Permissions:**
   - Ensure token has access to required entities
   - Test with minimal permissions first

3. **Token Storage:**
   - Ensure .env file is not committed to git
   - Check file permissions: `chmod 600 .env`

### MCP Server Issues

#### Problem: MCP server not starting

**Symptoms:**
- VS Code shows MCP server errors
- No server process running

**Diagnosis:**
```bash
# Check if server can start manually
uvx ha-mcp --help

# Test with environment variables
HOMEASSISTANT_URL=http://ha.local:8123 HOMEASSISTANT_TOKEN=token uvx ha-mcp

# Check VS Code settings
cat ~/.vscode/settings.json | grep -A 10 mcp
```

**Solutions:**

1. **Installation Issues:**
   ```bash
   # Reinstall ha-mcp
   uv pip uninstall ha-mcp
   uv pip install git+https://github.com/homeassistant-ai/ha-mcp.git

   # Clear cache
   uv cache clean
   ```

2. **VS Code Configuration:**
   ```json
   {
     "github.copilot.chat.modelContextProtocol.servers": {
       "home-assistant": {
         "command": "uvx",
         "args": ["ha-mcp"],
         "env": {
           "HOMEASSISTANT_URL": "http://homeassistant.local:8123",
           "HOMEASSISTANT_TOKEN": "your_token_here"
         }
       }
     }
   }
   ```

3. **Path Issues:**
   ```bash
   # Check if uvx is available
   which uvx

   # Add to PATH if needed
   export PATH="$HOME/.local/bin:$PATH"
   ```

## Performance Issues

### High Resource Usage

#### Problem: High CPU usage

**Symptoms:**
- System slowdown
- High CPU in task manager

**Diagnosis:**
```bash
# Check CPU usage
top -p $(pgrep -f ha-mcp)

# Profile Python code
python -m cProfile -s cumulative health_check.py

# Check for infinite loops
grep -r "while True" src/
```

**Solutions:**

1. **Reduce Logging:**
   ```bash
   export LOG_LEVEL=WARNING
   ```

2. **Optimize Code:**
   - Use async/await for I/O operations
   - Implement caching for repeated requests
   - Reduce polling frequency

3. **Resource Limits:**
   ```bash
   # Limit CPU usage (systemd)
   sudo systemctl set-property ha-mcp CPUQuota=50%
   ```

#### Problem: High memory usage

**Symptoms:**
- Out of memory errors
- System swapping

**Diagnosis:**
```bash
# Check memory usage
ps aux --sort=-%mem | grep ha-mcp

# Profile memory usage
python -m memory_profiler health_check.py

# Check for memory leaks
python -c "import tracemalloc; tracemalloc.start(); # run code; print(tracemalloc.get_traced_memory())"
```

**Solutions:**

1. **Memory Limits:**
   ```bash
   # Set memory limit (systemd)
   sudo systemctl set-property ha-mcp MemoryLimit=512M
   ```

2. **Optimize Data Structures:**
   - Use generators for large datasets
   - Implement pagination
   - Clear caches periodically

3. **Garbage Collection:**
   ```python
   import gc
   gc.collect()
   ```

### Slow Response Times

#### Problem: Slow API responses

**Symptoms:**
- Commands take long to execute
- Timeout errors

**Diagnosis:**
```bash
# Test API response time
time curl -H "Authorization: Bearer $HOMEASSISTANT_TOKEN" $HOMEASSISTANT_URL/api/states

# Check network latency
ping -c 5 homeassistant.local

# Profile request time
python -c "
import time
start = time.time()
# make request
print(f'Request took: {time.time() - start}s')
"
```

**Solutions:**

1. **Increase Timeouts:**
   ```bash
   export API_TIMEOUT=60
   ```

2. **Optimize Network:**
   - Use faster DNS servers
   - Enable HTTP/2 if supported
   - Reduce network hops

3. **Caching:**
   - Implement response caching
   - Cache entity states
   - Use connection pooling

## VS Code Integration Issues

### MCP Server Not Appearing

#### Problem: MCP server not listed in VS Code

**Symptoms:**
- No Home Assistant option in Copilot Chat
- MCP errors in output panel

**Diagnosis:**
```bash
# Check VS Code settings
cat ~/.vscode/settings.json

# Check extension installation
code --list-extensions | grep copilot

# Restart VS Code
# Check developer console for errors
```

**Solutions:**

1. **Install Extension:**
   - Install "GitHub Copilot Chat" extension
   - Restart VS Code

2. **Update Settings:**
   ```json
   {
     "github.copilot.chat.modelContextProtocol.servers": {
       "home-assistant": {
         "command": "uvx",
         "args": ["ha-mcp"],
         "env": {
           "HOMEASSISTANT_URL": "http://homeassistant.local:8123",
           "HOMEASSISTANT_TOKEN": "your_token_here"
         }
       }
     }
   }
   ```

3. **Clear Cache:**
   - Restart VS Code
   - Reload window: `Ctrl+Shift+P` → "Developer: Reload Window"

### Tool Execution Errors

#### Problem: Tools fail to execute

**Symptoms:**
- "Tool not found" errors
- "Permission denied" errors

**Diagnosis:**
```bash
# Check tool availability
uvx ha-mcp --list-tools

# Test tool execution
echo '{"method": "tools/call", "params": {"name": "get_entity_states"}}' | uvx ha-mcp

# Check permissions
ls -la ~/.local/bin/uvx
```

**Solutions:**

1. **Update ha-mcp:**
   ```bash
   uv pip install --upgrade git+https://github.com/homeassistant-ai/ha-mcp.git
   ```

2. **Check Tool Permissions:**
   - Ensure Home Assistant token has necessary permissions
   - Test individual tools manually

3. **VS Code Permissions:**
   - Grant VS Code access to system commands
   - Check workspace trust settings

## Logging and Debugging

### Log Analysis

#### Problem: Insufficient logging

**Symptoms:**
- Hard to debug issues
- Missing error details

**Solutions:**

1. **Enable Debug Logging:**
   ```bash
   export LOG_LEVEL=DEBUG
   ```

2. **Check Log Files:**
   ```bash
   # View logs
   tail -f logs/ha_mcp_server.log

   # Search for patterns
   grep "ERROR\|WARNING" logs/ha_mcp_server.log

   # Log rotation
   ls -la logs/
   ```

3. **Structured Logging:**
   ```python
   import logging
   logger = logging.getLogger(__name__)
   logger.info("Detailed message", extra={"key": "value"})
   ```

### Debug Mode

#### Problem: Need detailed debugging

**Solutions:**

1. **Enable Debug Mode:**
   ```bash
   export LOG_LEVEL=DEBUG
   export PYTHONPATH=/path/to/ha_mcp/src
   ```

2. **Use Debugger:**
   ```python
   import pdb; pdb.set_trace()
   ```

3. **Profile Performance:**
   ```bash
   python -m cProfile -s cumulative script.py
   ```

## Platform-Specific Issues

### Windows Issues

#### Problem: Path issues on Windows

**Symptoms:**
- "command not found" errors
- Path separator issues

**Solutions:**

1. **Use uv properly:**
   ```cmd
   uv run python script.py
   ```

2. **Check PATH:**
   ```cmd
   where uv
   where python
   ```

3. **Use forward slashes:**
   ```python
   # Instead of backslashes
   path = "C:/Users/user/ha_remote"
   ```

#### Problem: Permission issues

**Solutions:**

1. **Run as Administrator** for installation
2. **Check file permissions:**
   ```cmd
   icacls .env
   ```

3. **Use proper virtual environment:**
   ```cmd
   uv venv
   uv run python script.py
   ```

### Linux Issues

#### Problem: Systemd service issues

**Symptoms:**
- Service fails to start
- Permission denied errors

**Diagnosis:**
```bash
# Check service status
sudo systemctl status ha-mcp

# Check logs
sudo journalctl -u ha-mcp -f

# Test manually
sudo -u ha-mcp /opt/ha-mcp/venv/bin/python -m ha_mcp.server
```

**Solutions:**

1. **Fix Permissions:**
   ```bash
   sudo chown -R ha-mcp:ha-mcp /opt/ha-mcp
   sudo chmod 755 /opt/ha-mcp
   sudo chmod 600 /opt/ha-mcp/.env
   ```

2. **Update Service File:**
   ```bash
   sudo systemctl daemon-reload
   sudo systemctl restart ha-mcp
   ```

3. **Check Dependencies:**
   ```bash
   sudo -u ha-mcp /opt/ha-mcp/venv/bin/python -c "import ha_mcp"
   ```

### macOS Issues

#### Problem: Homebrew conflicts

**Symptoms:**
- Multiple Python installations
- Path conflicts

**Solutions:**

1. **Use uv exclusively:**
   ```bash
   brew uninstall python
   uv venv
   uv run python script.py
   ```

2. **Check PATH:**
   ```bash
   echo $PATH
   which python
   which uv
   ```

3. **Clean up:**
   ```bash
   rm -rf ~/Library/Python/
   uv cache clean
   ```

## Advanced Troubleshooting

### Network Debugging

#### Problem: Complex network issues

**Tools:**

1. **Wireshark/tcpdump:**
   ```bash
   # Capture traffic
   sudo tcpdump -i eth0 host homeassistant.local -w capture.pcap

   # Analyze with Wireshark
   wireshark capture.pcap
   ```

2. **Netcat for testing:**
   ```bash
   # Test connection
   nc -zv homeassistant.local 8123

   # Send raw HTTP
   echo -e "GET /api/ HTTP/1.1\r\nHost: homeassistant.local\r\n\r\n" | nc homeassistant.local 8123
   ```

3. **DNS debugging:**
   ```bash
   # Check DNS resolution
   dig homeassistant.local

   # Test different DNS servers
   dig @8.8.8.8 homeassistant.local
   ```

### Performance Profiling

#### Problem: Performance bottlenecks

**Tools:**

1. **Python profiling:**
   ```python
   import cProfile
   import pstats

   profiler = cProfile.Profile()
   profiler.enable()
   # code to profile
   profiler.disable()

   stats = pstats.Stats(profiler)
   stats.sort_stats('cumulative').print_stats()
   ```

2. **Memory profiling:**
   ```python
   from memory_profiler import profile

   @profile
   def my_function():
       # code to profile
       pass
   ```

3. **Line profiling:**
   ```python
   from line_profiler import LineProfiler

   lp = LineProfiler()
   lp.add_function(my_function)
   lp.run('my_function()')
   lp.print_stats()
   ```

### Database Issues (if applicable)

#### Problem: Database connectivity issues

**Diagnosis:**
```bash
# Check database status
sudo systemctl status postgresql

# Test connection
psql -h localhost -U ha_user -d ha_db

# Check database logs
sudo tail -f /var/log/postgresql/postgresql-*.log
```

**Solutions:**

1. **Restart Database:**
   ```bash
   sudo systemctl restart postgresql
   ```

2. **Check Configuration:**
   ```bash
   sudo -u postgres psql -c "SHOW config_file;"
   ```

3. **Repair Database:**
   ```bash
   sudo -u postgres reindexdb --all
   sudo -u postgres vacuumdb --all --analyze
   ```

## Recovery Procedures

### Emergency Recovery

#### Problem: Complete system failure

**Steps:**

1. **Isolate the issue:**
   ```bash
   # Stop all services
   sudo systemctl stop ha-mcp

   # Backup current state
   cp -r /opt/ha-mcp /opt/ha-mcp.backup
   ```

2. **Clean reinstall:**
   ```bash
   # Remove current installation
   rm -rf /opt/ha-mcp

   # Fresh install
   git clone https://github.com/homeassistant-ai/ha-mcp.git /opt/ha-mcp
   cd /opt/ha-mcp
   uv venv
   uv pip install -r requirements.txt
   ```

3. **Restore configuration:**
   ```bash
   cp /opt/ha-mcp.backup/.env /opt/ha-mcp/
   ```

4. **Test and restart:**
   ```bash
   python config_validator.py
   sudo systemctl start ha-mcp
   ```

### Data Recovery

#### Problem: Configuration lost

**Steps:**

1. **Check backups:**
   ```bash
   ls -la /opt/ha-mcp/backups/
   ```

2. **Restore from backup:**
   ```bash
   cp /opt/ha-mcp/backups/.env.latest /opt/ha-mcp/.env
   ```

3. **Regenerate sensitive data:**
   - Create new Home Assistant token
   - Update .env file

4. **Validate:**
   ```bash
   python config_validator.py
   ```

## Getting Help

### Support Resources

1. **Documentation:**
   - [Official Docs](https://homeassistant-ai.github.io/ha-mcp/)
   - [API Reference](API_REFERENCE.md)
   - [Development Guide](DEVELOPMENT.md)

2. **Community:**
   - [GitHub Issues](https://github.com/homeassistant-ai/ha-mcp/issues)
   - [GitHub Discussions](https://github.com/homeassistant-ai/ha-mcp/discussions)
   - [Home Assistant Community](https://community.home-assistant.io/)

3. **Debug Information:**
   When reporting issues, include:
   ```bash
   # System information
   uname -a
   python --version
   uv --version

   # Configuration (redacted)
   cat .env | grep -v TOKEN

   # Logs
   tail -50 logs/ha_mcp_server.log

   # Test results
   python health_check.py
   ```

### Escalation

If standard troubleshooting doesn't resolve the issue:

1. **Gather comprehensive information**
2. **Search existing issues**
3. **Create detailed bug report**
4. **Engage community support**
5. **Contact maintainers directly**

## Prevention

### Best Practices

1. **Regular Backups:**
   ```bash
   # Automate backups
   crontab -e
   # Add: 0 2 * * * /opt/ha-mcp/scripts/backup.sh
   ```

2. **Monitoring:**
   ```bash
   # Set up monitoring
   python health_check.py >> health.log 2>&1
   ```

3. **Updates:**
   ```bash
   # Regular updates
   uv pip install --upgrade -r requirements.txt
   ```

4. **Security:**
   - Rotate tokens regularly
   - Keep dependencies updated
   - Monitor for security advisories

This comprehensive troubleshooting guide should resolve most issues. If you encounter problems not covered here, please check the GitHub repository for the latest information or create an issue with detailed diagnostic information.