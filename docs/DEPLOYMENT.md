# Home Assistant MCP Server - Deployment Guide

## Overview

This guide covers various deployment scenarios for the Home Assistant MCP Server, from simple local installations to production deployments.

## Quick Start Deployment

### Local Development

```bash
# Install dependencies
uv pip install git+https://github.com/homeassistant-ai/ha-mcp.git

# Configure environment
cp .env.example .env
# Edit .env with your HA credentials

# Test connection
python test_connection.py

# Run health check
python health_check.py
```

### VS Code Integration

1. **Install Extension**: GitHub Copilot Chat
2. **Configure MCP**:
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
3. **Restart VS Code**
4. **Test**: Ask Copilot "What's the status of my lights?"

## Production Deployments

### Docker Deployment

#### Dockerfile

```dockerfile
FROM python:3.11-slim

# Set environment variables
ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1

# Create app user
RUN groupadd -r appuser && useradd -r -g appuser appuser

# Set work directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Create logs directory
RUN mkdir -p logs && chown -R appuser:appuser /app

# Switch to non-root user
USER appuser

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD python health_check.py || exit 1

# Expose port (if using HTTP server)
EXPOSE 3000

# Run application
CMD ["python", "-m", "ha_mcp.server"]
```

#### Docker Compose

```yaml
version: '3.8'

services:
  ha-mcp:
    build: .
    container_name: home-assistant-mcp
    restart: unless-stopped
    environment:
      - HOMEASSISTANT_URL=${HOMEASSISTANT_URL}
      - HOMEASSISTANT_TOKEN=${HOMEASSISTANT_TOKEN}
      - LOG_LEVEL=INFO
    volumes:
      - ./logs:/app/logs
      - ./config:/app/config:ro
    networks:
      - ha-network
    healthcheck:
      test: ["CMD", "python", "health_check.py"]
      interval: 30s
      timeout: 10s
      retries: 3
      start_period: 40s
    security_opt:
      - no-new-privileges:true
    read_only: true
    tmpfs:
      - /tmp

networks:
  ha-network:
    external: true
```

#### Build and Run

```bash
# Build image
docker build -t ha-mcp .

# Run container
docker run -d \
  --name ha-mcp \
  -e HOMEASSISTANT_URL=http://ha.local:8123 \
  -e HOMEASSISTANT_TOKEN=your_token \
  -v $(pwd)/logs:/app/logs \
  ha-mcp

# Check logs
docker logs ha-mcp

# Follow logs
docker logs -f ha-mcp
```

### Systemd Service

#### Service File

Create `/etc/systemd/system/ha-mcp.service`:

```ini
[Unit]
Description=Home Assistant MCP Server
After=network.target
Wants=network.target

[Service]
Type=simple
User=ha-mcp
Group=ha-mcp
WorkingDirectory=/opt/ha-mcp
ExecStart=/opt/ha-mcp/venv/bin/python -m ha_mcp.server
ExecReload=/bin/kill -HUP $MAINPID
Restart=always
RestartSec=5

# Environment
Environment=HOMEASSISTANT_URL=http://homeassistant.local:8123
EnvironmentFile=-/opt/ha-mcp/.env

# Security
NoNewPrivileges=yes
PrivateTmp=yes
ProtectSystem=strict
ReadWritePaths=/opt/ha-mcp/logs
ProtectHome=yes

# Resource limits
MemoryLimit=512M
CPUQuota=50%

# Logging
StandardOutput=journal
StandardError=journal
SyslogIdentifier=ha-mcp

[Install]
WantedBy=multi-user.target
```

#### Installation Steps

```bash
# Create user
sudo useradd -r -s /bin/false ha-mcp

# Create directories
sudo mkdir -p /opt/ha-mcp
sudo chown ha-mcp:ha-mcp /opt/ha-mcp

# Install application
sudo -u ha-mcp git clone https://github.com/homeassistant-ai/ha-mcp.git /opt/ha-mcp
cd /opt/ha-mcp
sudo -u ha-mcp uv venv
sudo -u ha-mcp uv pip install -r requirements.txt

# Configure environment
sudo -u ha-mcp cp .env.example .env
# Edit .env with your credentials

# Install service
sudo cp ha-mcp.service /etc/systemd/system/
sudo systemctl daemon-reload

# Enable and start
sudo systemctl enable ha-mcp
sudo systemctl start ha-mcp

# Check status
sudo systemctl status ha-mcp
sudo journalctl -u ha-mcp -f
```

### Kubernetes Deployment

#### Namespace

```yaml
apiVersion: v1
kind: Namespace
metadata:
  name: home-assistant
  labels:
    name: home-assistant
```

#### ConfigMap

```yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: ha-mcp-config
  namespace: home-assistant
data:
  LOG_LEVEL: "INFO"
  MCP_SERVER_NAME: "home-assistant"
```

#### Secret

```yaml
apiVersion: v1
kind: Secret
metadata:
  name: ha-mcp-secrets
  namespace: home-assistant
type: Opaque
data:
  # Base64 encoded values
  HOMEASSISTANT_URL: aHR0cDovL2hhLmxvY2FsOjgxMjM=
  HOMEASSISTANT_TOKEN: eW91cl90b2tlbl9oZXJl
```

#### Deployment

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: ha-mcp
  namespace: home-assistant
  labels:
    app: ha-mcp
spec:
  replicas: 2
  selector:
    matchLabels:
      app: ha-mcp
  template:
    metadata:
      labels:
        app: ha-mcp
    spec:
      containers:
      - name: ha-mcp
        image: ha-mcp:latest
        ports:
        - containerPort: 3000
          name: http
        env:
        - name: HOMEASSISTANT_URL
          valueFrom:
            secretKeyRef:
              name: ha-mcp-secrets
              key: HOMEASSISTANT_URL
        - name: HOMEASSISTANT_TOKEN
          valueFrom:
            secretKeyRef:
              name: ha-mcp-secrets
              key: HOMEASSISTANT_TOKEN
        - name: LOG_LEVEL
          valueFrom:
            configMapKeyRef:
              name: ha-mcp-config
              key: LOG_LEVEL
        resources:
          requests:
            memory: "128Mi"
            cpu: "100m"
          limits:
            memory: "512Mi"
            cpu: "500m"
        livenessProbe:
          httpGet:
            path: /health
            port: 3000
          initialDelaySeconds: 30
          periodSeconds: 10
        readinessProbe:
          httpGet:
            path: /ready
            port: 3000
          initialDelaySeconds: 5
          periodSeconds: 5
        volumeMounts:
        - name: logs
          mountPath: /app/logs
      volumes:
      - name: logs
        emptyDir: {}
      securityContext:
        runAsNonRoot: true
        runAsUser: 1000
        readOnlyRootFilesystem: true
        allowPrivilegeEscalation: false
```

#### Service

```yaml
apiVersion: v1
kind: Service
metadata:
  name: ha-mcp-service
  namespace: home-assistant
spec:
  selector:
    app: ha-mcp
  ports:
  - port: 3000
    targetPort: 3000
    protocol: TCP
  type: ClusterIP
```

#### Ingress

```yaml
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: ha-mcp-ingress
  namespace: home-assistant
  annotations:
    nginx.ingress.kubernetes.io/ssl-redirect: "true"
    cert-manager.io/cluster-issuer: "letsencrypt-prod"
spec:
  tls:
  - hosts:
    - mcp.yourdomain.com
    secretName: ha-mcp-tls
  rules:
  - host: mcp.yourdomain.com
    http:
      paths:
      - path: /
        pathType: Prefix
        backend:
          service:
            name: ha-mcp-service
            port:
              number: 3000
```

#### HPA (Horizontal Pod Autoscaler)

```yaml
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: ha-mcp-hpa
  namespace: home-assistant
spec:
  scaleTargetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: ha-mcp
  minReplicas: 1
  maxReplicas: 10
  metrics:
  - type: Resource
    resource:
      name: cpu
      target:
        type: Utilization
        averageUtilization: 70
  - type: Resource
    resource:
      name: memory
      target:
        type: Utilization
        averageUtilization: 80
```

### Cloud Deployments

#### AWS ECS

```hcl
# Terraform example
resource "aws_ecs_task_definition" "ha_mcp" {
  family                   = "ha-mcp"
  network_mode             = "awsvpc"
  requires_compatibilities = ["FARGATE"]
  cpu                      = "256"
  memory                   = "512"

  container_definitions = jsonencode([
    {
      name  = "ha-mcp"
      image = "ha-mcp:latest"

      environment = [
        {
          name  = "HOMEASSISTANT_URL"
          value = var.homeassistant_url
        },
        {
          name  = "HOMEASSISTANT_TOKEN"
          value = var.homeassistant_token
        }
      ]

      logConfiguration = {
        logDriver = "awslogs"
        options = {
          awslogs-group         = "/ecs/ha-mcp"
          awslogs-region        = var.region
          awslogs-stream-prefix = "ecs"
        }
      }
    }
  ])
}
```

#### Google Cloud Run

```yaml
apiVersion: serving.knative.dev/v1
kind: Service
metadata:
  name: ha-mcp
spec:
  template:
    spec:
      containers:
      - image: gcr.io/project-id/ha-mcp:latest
        env:
        - name: HOMEASSISTANT_URL
          value: "http://ha.local:8123"
        - name: HOMEASSISTANT_TOKEN
          valueFrom:
            secretKeyRef:
              name: ha-mcp-secrets
              key: HOMEASSISTANT_TOKEN
        resources:
          limits:
            cpu: "1000m"
            memory: "512Mi"
        startupProbe:
          httpGet:
            path: /health
          initialDelaySeconds: 10
          periodSeconds: 5
```

## Configuration Management

### Environment Variables

#### Required
- `HOMEASSISTANT_URL`: Full URL to Home Assistant instance
- `HOMEASSISTANT_TOKEN`: Long-lived access token

#### Optional
- `LOG_LEVEL`: Logging level (DEBUG, INFO, WARNING, ERROR)
- `MCP_SERVER_NAME`: Server name in VS Code
- `API_TIMEOUT`: API timeout in seconds (default: 30)
- `MAX_RETRIES`: Maximum API retry attempts (default: 3)
- `CACHE_TTL`: Cache TTL in seconds (default: 300)

### Secrets Management

#### Docker Secrets
```bash
# Create secrets
echo "http://ha.local:8123" | docker secret create ha_url -
echo "your_token" | docker secret create ha_token -

# Use in compose
version: '3.8'
services:
  ha-mcp:
    secrets:
      - ha_url
      - ha_token
    environment:
      - HOMEASSISTANT_URL_FILE=/run/secrets/ha_url
      - HOMEASSISTANT_TOKEN_FILE=/run/secrets/ha_token
```

#### Kubernetes Secrets
```bash
# Create secret
kubectl create secret generic ha-mcp-secrets \
  --from-literal=HOMEASSISTANT_URL=http://ha.local:8123 \
  --from-literal=HOMEASSISTANT_TOKEN=your_token
```

#### AWS Secrets Manager
```python
import boto3

def get_secret():
    client = boto3.client('secretsmanager')
    response = client.get_secret_value(SecretId='ha-mcp-config')
    return json.loads(response['SecretString'])
```

## Monitoring and Observability

### Health Checks

#### HTTP Endpoint
```python
from fastapi import FastAPI

app = FastAPI()

@app.get("/health")
async def health_check():
    return await health_checker.run_all_checks()

@app.get("/ready")
async def readiness_check():
    # Quick check for service availability
    return {"status": "ready"}
```

#### Metrics Collection

```python
from prometheus_client import Counter, Histogram, generate_latest

REQUEST_COUNT = Counter('ha_mcp_requests_total', 'Total requests', ['method', 'endpoint'])
REQUEST_LATENCY = Histogram('ha_mcp_request_latency_seconds', 'Request latency', ['method', 'endpoint'])

@app.middleware("http")
async def metrics_middleware(request, call_next):
    start_time = time.time()
    response = await call_next(request)
    request_time = time.time() - start_time

    REQUEST_COUNT.labels(request.method, request.url.path).inc()
    REQUEST_LATENCY.labels(request.method, request.url.path).observe(request_time)

    return response

@app.get("/metrics")
def metrics():
    return generate_latest()
```

### Logging

#### Structured Logging
```python
import structlog

logger = structlog.get_logger()

def log_request(request_id, method, url, status_code, duration):
    logger.info(
        "Request completed",
        request_id=request_id,
        method=method,
        url=url,
        status_code=status_code,
        duration=duration,
        extra={
            "user_agent": request.headers.get("user-agent"),
            "ip": request.client.host
        }
    )
```

#### Log Aggregation
- **ELK Stack**: Elasticsearch, Logstash, Kibana
- **EFK Stack**: Elasticsearch, Fluentd, Kibana
- **CloudWatch**: AWS logging service
- **Stackdriver**: Google Cloud logging

### Alerting

#### Prometheus Alerts
```yaml
groups:
- name: ha-mcp
  rules:
  - alert: HighErrorRate
    expr: rate(http_requests_total{status=~"5.."}[5m]) > 0.1
    for: 5m
    labels:
      severity: critical
    annotations:
      summary: "High error rate detected"
      description: "Error rate is {{ $value }} errors per second"

  - alert: SlowResponseTime
    expr: histogram_quantile(0.95, rate(http_request_duration_seconds_bucket[5m])) > 5
    for: 5m
    labels:
      severity: warning
    annotations:
      summary: "Slow response time detected"
      description: "95th percentile response time is {{ $value }}s"
```

## Backup and Recovery

### Configuration Backup
```bash
#!/bin/bash
# Daily backup script

BACKUP_DIR="/opt/ha-mcp/backups"
DATE=$(date +%Y%m%d_%H%M%S)

# Create backup directory
mkdir -p $BACKUP_DIR

# Backup configuration
cp /opt/ha-mcp/.env $BACKUP_DIR/.env.$DATE

# Backup logs
tar -czf $BACKUP_DIR/logs.$DATE.tar.gz /opt/ha-mcp/logs/

# Clean old backups (keep last 7 days)
find $BACKUP_DIR -name "*.env.*" -mtime +7 -delete
find $BACKUP_DIR -name "*.tar.gz" -mtime +7 -delete
```

### Disaster Recovery

1. **Stop Service**: `sudo systemctl stop ha-mcp`
2. **Restore Backup**: Copy latest backup files
3. **Validate Configuration**: Run `python config_validator.py`
4. **Start Service**: `sudo systemctl start ha-mcp`
5. **Verify Operation**: Check logs and run health check

## Performance Tuning

### Resource Optimization

#### Memory Usage
```python
# Memory profiling
from memory_profiler import profile

@profile
def process_large_dataset():
    # Monitor memory usage
    pass
```

#### CPU Optimization
```python
import asyncio
from concurrent.futures import ThreadPoolExecutor

# Use thread pool for CPU-bound tasks
executor = ThreadPoolExecutor(max_workers=4)

async def cpu_intensive_task(data):
    loop = asyncio.get_event_loop()
    return await loop.run_in_executor(executor, process_data, data)
```

### Caching Strategy

```python
from cachetools import TTLCache
import asyncio

class EntityCache:
    def __init__(self, ttl=300):
        self.cache = TTLCache(maxsize=1000, ttl=ttl)
        self.lock = asyncio.Lock()

    async def get(self, entity_id):
        async with self.lock:
            return self.cache.get(entity_id)

    async def set(self, entity_id, data):
        async with self.lock:
            self.cache[entity_id] = data
```

### Connection Pooling

```python
import aiohttp

# Configure connection pool
connector = aiohttp.TCPConnector(
    limit=100,      # Max connections
    limit_per_host=10,  # Per host
    ttl_dns_cache=300,  # DNS cache TTL
    use_dns_cache=True
)

async with aiohttp.ClientSession(connector=connector) as session:
    # Use session for requests
    pass
```

## Security Hardening

### Network Security

#### Firewall Rules
```bash
# UFW rules
sudo ufw allow 3000/tcp comment 'HA MCP Server'
sudo ufw --force enable

# iptables rules
sudo iptables -A INPUT -p tcp --dport 3000 -j ACCEPT
sudo iptables -A INPUT -p tcp --dport 22 -j ACCEPT
sudo iptables -A INPUT -j DROP
```

#### SSL/TLS Configuration
```nginx
server {
    listen 443 ssl http2;
    server_name mcp.yourdomain.com;

    ssl_certificate /etc/ssl/certs/ha-mcp.crt;
    ssl_certificate_key /etc/ssl/private/ha-mcp.key;

    location / {
        proxy_pass http://localhost:3000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

### Application Security

#### Input Validation
```python
from pydantic import BaseModel, validator

class EntityControlRequest(BaseModel):
    entity_id: str
    service: str
    service_data: dict = {}

    @validator('entity_id')
    def validate_entity_id(cls, v):
        if not v.startswith(('light.', 'switch.', 'climate.', 'cover.')):
            raise ValueError('Invalid entity domain')
        return v

    @validator('service')
    def validate_service(cls, v):
        allowed_services = ['turn_on', 'turn_off', 'set_temperature']
        if v not in allowed_services:
            raise ValueError('Service not allowed')
        return v
```

#### Rate Limiting
```python
from slowapi import Limiter
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)

@app.post("/control-entity")
@limiter.limit("60/minute")
async def control_entity(request: EntityControlRequest):
    # Implementation
    pass
```

#### Authentication
```python
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import jwt, JWTError

security = HTTPBearer()

async def verify_token(credentials: HTTPAuthorizationCredentials = Depends(security)):
    try:
        payload = jwt.decode(credentials.credentials, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid token")
```

## Troubleshooting Deployments

### Common Issues

#### Container Issues
```bash
# Check container logs
docker logs ha-mcp

# Check container status
docker ps -a | grep ha-mcp

# Restart container
docker restart ha-mcp

# Debug container
docker run -it --entrypoint /bin/bash ha-mcp
```

#### Kubernetes Issues
```bash
# Check pod status
kubectl get pods -n home-assistant

# Check pod logs
kubectl logs -n home-assistant deployment/ha-mcp

# Describe pod
kubectl describe pod -n home-assistant <pod-name>

# Check events
kubectl get events -n home-assistant --sort-by=.metadata.creationTimestamp
```

#### Service Issues
```bash
# Check systemd status
sudo systemctl status ha-mcp

# Check journal logs
sudo journalctl -u ha-mcp -f

# Restart service
sudo systemctl restart ha-mcp

# Check resource usage
sudo systemctl show ha-mcp -p CPUUsageNS,MEMUsage
```

### Performance Issues

#### High Memory Usage
```bash
# Check memory usage
ps aux --sort=-%mem | head

# Memory profiling
python -m memory_profiler script.py

# Check for memory leaks
python -c "import tracemalloc; tracemalloc.start(); # run code; print(tracemalloc.get_traced_memory())"
```

#### High CPU Usage
```bash
# Check CPU usage
top -p $(pgrep -f ha-mcp)

# Profile CPU usage
python -m cProfile -s cumulative script.py

# Check for blocking operations
python -c "import asyncio; asyncio.run(main())" --profile
```

### Network Issues

#### Connectivity Problems
```bash
# Test Home Assistant connection
curl -H "Authorization: Bearer $TOKEN" $HA_URL/api/

# Check DNS resolution
nslookup homeassistant.local

# Test network connectivity
ping homeassistant.local

# Check firewall rules
sudo ufw status
sudo iptables -L
```

#### SSL/TLS Issues
```bash
# Test SSL connection
openssl s_client -connect mcp.yourdomain.com:443

# Check certificate
openssl x509 -in /etc/ssl/certs/ha-mcp.crt -text -noout

# Renew certificate
certbot renew
```

## Maintenance Procedures

### Regular Maintenance

#### Log Rotation
```bash
# Configure logrotate
cat > /etc/logrotate.d/ha-mcp << EOF
/opt/ha-mcp/logs/*.log {
    daily
    rotate 7
    compress
    delaycompress
    missingok
    notifempty
    create 0644 ha-mcp ha-mcp
    postrotate
        systemctl reload ha-mcp
    endscript
}
EOF
```

#### Dependency Updates
```bash
# Update dependencies
uv pip install --upgrade -r requirements.txt

# Check for security vulnerabilities
uv pip install safety
safety check

# Update base image (Docker)
docker pull python:3.11-slim
docker build --no-cache -t ha-mcp .
```

#### Database Maintenance (if applicable)
```bash
# Backup database
pg_dump ha_mcp > backup.sql

# Vacuum database
psql -d ha_mcp -c "VACUUM ANALYZE;"

# Reindex database
psql -d ha_mcp -c "REINDEX DATABASE ha_mcp;"
```

### Emergency Procedures

#### Service Outage
1. Check system resources: `top`, `df -h`, `free -h`
2. Review recent logs: `journalctl -u ha-mcp --since "1 hour ago"`
3. Check network connectivity: `ping`, `curl`
4. Restart service: `sudo systemctl restart ha-mcp`
5. If restart fails, check configuration and dependencies

#### Data Loss Recovery
1. Stop service immediately
2. Identify last good backup
3. Restore from backup
4. Validate restored data
5. Restart service
6. Monitor for issues

#### Security Incident
1. Isolate affected system
2. Preserve evidence (logs, memory dumps)
3. Notify security team
4. Apply security patches
5. Change credentials
6. Monitor for similar incidents

## Support and Resources

- [GitHub Issues](https://github.com/homeassistant-ai/ha-mcp/issues)
- [Documentation](https://homeassistant-ai.github.io/ha-mcp/)
- [Community Forums](https://community.home-assistant.io/)
- [Docker Hub](https://hub.docker.com/r/homeassistant/ha-mcp)
- [Kubernetes Examples](https://github.com/homeassistant-ai/ha-mcp/tree/main/k8s)