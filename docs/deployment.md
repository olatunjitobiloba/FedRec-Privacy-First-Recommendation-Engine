# 🚀 FedRec Production Deployment Guide
**Privacy-First Federated Learning Recommendation Engine**

> **Enterprise-Grade Deployment**: Complete guide for deploying FedRec to production with scalability, security, and monitoring.

---

## 📋 **DEPLOYMENT OVERVIEW**

### **Architecture Tiers**
- **🏠 Local Development**: Single machine, simulated devices
- **☁️ Cloud Staging**: Multi-node cluster, realistic load testing
- **🌍 Production**: Global deployment, 1M+ devices, enterprise SLA

### **Technology Stack**
```yaml
Core Application:
  - Python 3.9+
  - PyTorch 2.0+
  - Streamlit
  - Pandas/NumPy

Infrastructure:
  - Docker & Kubernetes
  - Redis (model caching)
  - PostgreSQL (metadata)
  - MongoDB (device data)
  - Prometheus (monitoring)
  - Grafana (dashboards)

Cloud Providers:
  - AWS (recommended)
  - Google Cloud Platform
  - Microsoft Azure
```

---

## 🐳 **CONTAINERIZATION**

### **1. Dockerfile**
```dockerfile
# Production Dockerfile for FedRec
FROM python:3.9-slim

# Set working directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Create non-root user for security
RUN useradd -m -u 1000 fedrec && chown -R fedrec:fedrec /app
USER fedrec

# Expose port
EXPOSE 8501

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
  CMD curl -f http://localhost:8501/_stcore/health || exit 1

# Start application
CMD ["streamlit", "run", "app.py", "--server.port=8501", "--server.address=0.0.0.0"]
```

### **2. Docker Compose (Development)**
```yaml
version: '3.8'

services:
  fedrec-app:
    build: .
    ports:
      - "8501:8501"
    environment:
      - ENVIRONMENT=development
      - REDIS_URL=redis://redis:6379
      - POSTGRES_URL=postgresql://postgres:password@postgres:5432/fedrec
    depends_on:
      - redis
      - postgres
    volumes:
      - ./data:/app/data
      - ./logs:/app/logs

  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"
    command: redis-server --appendonly yes
    volumes:
      - redis_data:/data

  postgres:
    image: postgres:15-alpine
    environment:
      - POSTGRES_DB=fedrec
      - POSTGRES_USER=postgres
      - POSTGRES_PASSWORD=password
    ports:
      - "5432:5432"
    volumes:
      - postgres_data:/var/lib/postgresql/data
      - ./sql/init.sql:/docker-entrypoint-initdb.d/init.sql

  mongodb:
    image: mongo:6
    ports:
      - "27017:27017"
    environment:
      - MONGO_INITDB_ROOT_USERNAME=admin
      - MONGO_INITDB_ROOT_PASSWORD=password
    volumes:
      - mongodb_data:/data/db

volumes:
  redis_data:
  postgres_data:
  mongodb_data:
```

### **3. Build and Test**
```bash
# Build Docker image
docker build -t fedrec:latest .

# Run with Docker Compose
docker-compose up -d

# Check health
docker-compose ps
curl http://localhost:8501/_stcore/health

# View logs
docker-compose logs -f fedrec-app
```

---

## ☸️ **KUBERNETES DEPLOYMENT**

### **1. Namespace and ConfigMap**
```yaml
# k8s/namespace.yaml
apiVersion: v1
kind: Namespace
metadata:
  name: fedrec-production

---
# k8s/configmap.yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: fedrec-config
  namespace: fedrec-production
data:
  ENVIRONMENT: "production"
  LOG_LEVEL: "INFO"
  PRIVACY_EPSILON: "1.0"
  PRIVACY_DELTA: "1e-5"
  K_ANONYMITY: "5"
  MAX_DEVICES: "1000000"
```

### **2. Secrets Management**
```yaml
# k8s/secrets.yaml
apiVersion: v1
kind: Secret
metadata:
  name: fedrec-secrets
  namespace: fedrec-production
type: Opaque
data:
  # Base64 encoded values
  POSTGRES_PASSWORD: <base64-encoded-password>
  MONGODB_PASSWORD: <base64-encoded-password>
  REDIS_PASSWORD: <base64-encoded-password>
  JWT_SECRET: <base64-encoded-jwt-secret>
```

### **3. Application Deployment**
```yaml
# k8s/deployment.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: fedrec-app
  namespace: fedrec-production
  labels:
    app: fedrec
    component: app
spec:
  replicas: 3
  strategy:
    type: RollingUpdate
    rollingUpdate:
      maxSurge: 1
      maxUnavailable: 0
  selector:
    matchLabels:
      app: fedrec
      component: app
  template:
    metadata:
      labels:
        app: fedrec
        component: app
    spec:
      containers:
      - name: fedrec-app
        image: fedrec:v1.0.0
        ports:
        - containerPort: 8501
          name: http
        env:
        - name: ENVIRONMENT
          valueFrom:
            configMapKeyRef:
              name: fedrec-config
              key: ENVIRONMENT
        - name: POSTGRES_PASSWORD
          valueFrom:
            secretKeyRef:
              name: fedrec-secrets
              key: POSTGRES_PASSWORD
        resources:
          requests:
            memory: "512Mi"
            cpu: "250m"
          limits:
            memory: "2Gi"
            cpu: "1000m"
        livenessProbe:
          httpGet:
            path: /_stcore/health
            port: 8501
          initialDelaySeconds: 30
          periodSeconds: 10
        readinessProbe:
          httpGet:
            path: /_stcore/health
            port: 8501
          initialDelaySeconds: 5
          periodSeconds: 5
        volumeMounts:
        - name: data-volume
          mountPath: /app/data
        - name: logs-volume
          mountPath: /app/logs
      volumes:
      - name: data-volume
        persistentVolumeClaim:
          claimName: fedrec-data-pvc
      - name: logs-volume
        persistentVolumeClaim:
          claimName: fedrec-logs-pvc
```

### **4. Service and Ingress**
```yaml
# k8s/service.yaml
apiVersion: v1
kind: Service
metadata:
  name: fedrec-service
  namespace: fedrec-production
spec:
  selector:
    app: fedrec
    component: app
  ports:
  - port: 80
    targetPort: 8501
    name: http
  type: ClusterIP

---
# k8s/ingress.yaml
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: fedrec-ingress
  namespace: fedrec-production
  annotations:
    kubernetes.io/ingress.class: nginx
    cert-manager.io/cluster-issuer: letsencrypt-prod
    nginx.ingress.kubernetes.io/ssl-redirect: "true"
    nginx.ingress.kubernetes.io/force-ssl-redirect: "true"
spec:
  tls:
  - hosts:
    - fedrec.yourdomain.com
    secretName: fedrec-tls
  rules:
  - host: fedrec.yourdomain.com
    http:
      paths:
      - path: /
        pathType: Prefix
        backend:
          service:
            name: fedrec-service
            port:
              number: 80
```

### **5. Persistent Storage**
```yaml
# k8s/storage.yaml
apiVersion: v1
kind: PersistentVolumeClaim
metadata:
  name: fedrec-data-pvc
  namespace: fedrec-production
spec:
  accessModes:
  - ReadWriteMany
  resources:
    requests:
      storage: 100Gi
  storageClassName: fast-ssd

---
apiVersion: v1
kind: PersistentVolumeClaim
metadata:
  name: fedrec-logs-pvc
  namespace: fedrec-production
spec:
  accessModes:
  - ReadWriteMany
  resources:
    requests:
      storage: 50Gi
  storageClassName: standard
```

---

## 🗄️ **DATABASE SETUP**

### **1. PostgreSQL (Metadata)**
```sql
-- sql/init.sql
CREATE DATABASE fedrec_production;

\c fedrec_production;

-- Users table
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    user_hash VARCHAR(64) UNIQUE NOT NULL,
    device_type VARCHAR(50),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_active TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Models table
CREATE TABLE models (
    id SERIAL PRIMARY KEY,
    version VARCHAR(20) NOT NULL,
    model_path VARCHAR(255) NOT NULL,
    privacy_score DECIMAL(3,2),
    accuracy DECIMAL(5,4),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    is_active BOOLEAN DEFAULT FALSE
);

-- Training rounds table
CREATE TABLE training_rounds (
    id SERIAL PRIMARY KEY,
    round_number INTEGER NOT NULL,
    participating_devices INTEGER,
    avg_loss DECIMAL(10,8),
    privacy_budget_used DECIMAL(5,4),
    duration_seconds INTEGER,
    completed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Privacy audits table
CREATE TABLE privacy_audits (
    id SERIAL PRIMARY KEY,
    audit_type VARCHAR(50),
    privacy_score DECIMAL(3,2),
    k_anonymity_level INTEGER,
    epsilon_used DECIMAL(5,4),
    recommendations TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Indexes for performance
CREATE INDEX idx_users_hash ON users(user_hash);
CREATE INDEX idx_models_version ON models(version);
CREATE INDEX idx_training_rounds_number ON training_rounds(round_number);
CREATE INDEX idx_privacy_audits_type ON privacy_audits(audit_type);
```

### **2. MongoDB (Device Data)**
```javascript
// mongodb/init.js
db = db.getSiblingDB('fedrec_production');

// Device data collection
db.createCollection('device_data', {
  validator: {
    $jsonSchema: {
      bsonType: "object",
      required: ["device_id", "user_hash", "ratings", "timestamp"],
      properties: {
        device_id: { bsonType: "string" },
        user_hash: { bsonType: "string" },
        device_type: { bsonType: "string" },
        ratings: {
          bsonType: "array",
          items: {
            bsonType: "object",
            required: ["item_id", "rating"],
            properties: {
              item_id: { bsonType: "int" },
              rating: { bsonType: "double" }
            }
          }
        },
        timestamp: { bsonType: "date" },
        privacy_applied: { bsonType: "bool" }
      }
    }
  }
});

// Model weights collection
db.createCollection('model_weights', {
  validator: {
    $jsonSchema: {
      bsonType: "object",
      required: ["device_id", "round_number", "weights", "timestamp"],
      properties: {
        device_id: { bsonType: "string" },
        round_number: { bsonType: "int" },
        weights: { bsonType: "object" },
        data_size: { bsonType: "int" },
        local_loss: { bsonType: "double" },
        timestamp: { bsonType: "date" }
      }
    }
  }
});

// Create indexes
db.device_data.createIndex({ "device_id": 1, "timestamp": -1 });
db.device_data.createIndex({ "user_hash": 1 });
db.model_weights.createIndex({ "round_number": 1, "device_id": 1 });
db.model_weights.createIndex({ "timestamp": -1 });
```

### **3. Redis (Caching)**
```bash
# Redis configuration for production
# redis.conf

# Memory optimization
maxmemory 2gb
maxmemory-policy allkeys-lru

# Persistence
save 900 1
save 300 10
save 60 10000

# Security
requirepass your-redis-password

# Network
bind 0.0.0.0
port 6379

# Logging
loglevel notice
logfile /var/log/redis/redis-server.log
```

---

## 📊 **MONITORING & OBSERVABILITY**

### **1. Prometheus Configuration**
```yaml
# monitoring/prometheus.yaml
global:
  scrape_interval: 15s
  evaluation_interval: 15s

rule_files:
  - "fedrec_rules.yml"

scrape_configs:
  - job_name: 'fedrec-app'
    static_configs:
      - targets: ['fedrec-service:80']
    metrics_path: '/metrics'
    scrape_interval: 10s

  - job_name: 'kubernetes-pods'
    kubernetes_sd_configs:
      - role: pod
    relabel_configs:
      - source_labels: [__meta_kubernetes_pod_annotation_prometheus_io_scrape]
        action: keep
        regex: true
```

### **2. Grafana Dashboard**
```json
{
  "dashboard": {
    "title": "FedRec Production Metrics",
    "panels": [
      {
        "title": "Privacy Score",
        "type": "stat",
        "targets": [
          {
            "expr": "fedrec_privacy_score",
            "legendFormat": "Privacy Score"
          }
        ]
      },
      {
        "title": "Active Devices",
        "type": "graph",
        "targets": [
          {
            "expr": "fedrec_active_devices",
            "legendFormat": "Active Devices"
          }
        ]
      },
      {
        "title": "Training Round Performance",
        "type": "graph",
        "targets": [
          {
            "expr": "fedrec_training_loss",
            "legendFormat": "Training Loss"
          },
          {
            "expr": "fedrec_model_accuracy",
            "legendFormat": "Model Accuracy"
          }
        ]
      },
      {
        "title": "Privacy Budget Usage",
        "type": "graph",
        "targets": [
          {
            "expr": "fedrec_privacy_budget_used",
            "legendFormat": "Budget Used"
          }
        ]
      }
    ]
  }
}
```

### **3. Application Metrics**
```python
# Add to app.py for production metrics
from prometheus_client import Counter, Histogram, Gauge, start_http_server

# Metrics
PRIVACY_SCORE = Gauge('fedrec_privacy_score', 'Current privacy score')
ACTIVE_DEVICES = Gauge('fedrec_active_devices', 'Number of active devices')
TRAINING_LOSS = Gauge('fedrec_training_loss', 'Current training loss')
MODEL_ACCURACY = Gauge('fedrec_model_accuracy', 'Current model accuracy')
PRIVACY_BUDGET_USED = Gauge('fedrec_privacy_budget_used', 'Privacy budget consumed')

REQUEST_COUNT = Counter('fedrec_requests_total', 'Total requests', ['method', 'endpoint'])
REQUEST_DURATION = Histogram('fedrec_request_duration_seconds', 'Request duration')

# Start metrics server
start_http_server(8000)
```

---

## 🔒 **SECURITY CONFIGURATION**

### **1. Network Policies**
```yaml
# k8s/network-policy.yaml
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: fedrec-network-policy
  namespace: fedrec-production
spec:
  podSelector:
    matchLabels:
      app: fedrec
  policyTypes:
  - Ingress
  - Egress
  ingress:
  - from:
    - namespaceSelector:
        matchLabels:
          name: ingress-nginx
    ports:
    - protocol: TCP
      port: 8501
  egress:
  - to:
    - namespaceSelector:
        matchLabels:
          name: kube-system
    ports:
    - protocol: TCP
      port: 53
    - protocol: UDP
      port: 53
  - to: []
    ports:
    - protocol: TCP
      port: 5432  # PostgreSQL
    - protocol: TCP
      port: 6379  # Redis
    - protocol: TCP
      port: 27017 # MongoDB
```

### **2. Pod Security Policy**
```yaml
# k8s/pod-security-policy.yaml
apiVersion: policy/v1beta1
kind: PodSecurityPolicy
metadata:
  name: fedrec-psp
spec:
  privileged: false
  allowPrivilegeEscalation: false
  requiredDropCapabilities:
    - ALL
  volumes:
    - 'configMap'
    - 'emptyDir'
    - 'projected'
    - 'secret'
    - 'downwardAPI'
    - 'persistentVolumeClaim'
  runAsUser:
    rule: 'MustRunAsNonRoot'
  seLinux:
    rule: 'RunAsAny'
  fsGroup:
    rule: 'RunAsAny'
```

### **3. SSL/TLS Configuration**
```yaml
# k8s/certificate.yaml
apiVersion: cert-manager.io/v1
kind: Certificate
metadata:
  name: fedrec-tls
  namespace: fedrec-production
spec:
  secretName: fedrec-tls
  issuerRef:
    name: letsencrypt-prod
    kind: ClusterIssuer
  dnsNames:
  - fedrec.yourdomain.com
  - api.fedrec.yourdomain.com
```

---

## 🚀 **DEPLOYMENT SCRIPTS**

### **1. Deployment Script**
```bash
#!/bin/bash
# deploy.sh - Production deployment script

set -e

# Configuration
NAMESPACE="fedrec-production"
IMAGE_TAG=${1:-latest}
ENVIRONMENT=${2:-production}

echo "🚀 Deploying FedRec to ${ENVIRONMENT}"
echo "📦 Image tag: ${IMAGE_TAG}"

# Create namespace if it doesn't exist
kubectl create namespace ${NAMESPACE} --dry-run=client -o yaml | kubectl apply -f -

# Apply configurations
echo "📋 Applying configurations..."
kubectl apply -f k8s/configmap.yaml
kubectl apply -f k8s/secrets.yaml
kubectl apply -f k8s/storage.yaml

# Deploy databases
echo "🗄️ Deploying databases..."
kubectl apply -f k8s/postgres.yaml
kubectl apply -f k8s/mongodb.yaml
kubectl apply -f k8s/redis.yaml

# Wait for databases
echo "⏳ Waiting for databases..."
kubectl wait --for=condition=ready pod -l app=postgres -n ${NAMESPACE} --timeout=300s
kubectl wait --for=condition=ready pod -l app=mongodb -n ${NAMESPACE} --timeout=300s
kubectl wait --for=condition=ready pod -l app=redis -n ${NAMESPACE} --timeout=300s

# Update deployment image
sed -i "s|image: fedrec:.*|image: fedrec:${IMAGE_TAG}|g" k8s/deployment.yaml

# Deploy application
echo "🏗️ Deploying application..."
kubectl apply -f k8s/deployment.yaml
kubectl apply -f k8s/service.yaml
kubectl apply -f k8s/ingress.yaml

# Wait for deployment
echo "⏳ Waiting for deployment..."
kubectl rollout status deployment/fedrec-app -n ${NAMESPACE} --timeout=600s

# Deploy monitoring
echo "📊 Deploying monitoring..."
kubectl apply -f monitoring/

# Health check
echo "🏥 Running health checks..."
sleep 30
kubectl get pods -n ${NAMESPACE}
kubectl get services -n ${NAMESPACE}
kubectl get ingress -n ${NAMESPACE}

# Get external IP
EXTERNAL_IP=$(kubectl get ingress fedrec-ingress -n ${NAMESPACE} -o jsonpath='{.status.loadBalancer.ingress[0].ip}')
echo "🌐 External IP: ${EXTERNAL_IP}"
echo "✅ Deployment complete!"
echo "🔗 Access your application at: https://fedrec.yourdomain.com"
```

### **2. Rollback Script**
```bash
#!/bin/bash
# rollback.sh - Rollback to previous version

set -e

NAMESPACE="fedrec-production"
REVISION=${1:-}

echo "🔄 Rolling back FedRec deployment..."

if [ -z "$REVISION" ]; then
  echo "📋 Available revisions:"
  kubectl rollout history deployment/fedrec-app -n ${NAMESPACE}
  echo "Usage: ./rollback.sh <revision-number>"
  exit 1
fi

echo "⏪ Rolling back to revision ${REVISION}..."
kubectl rollout undo deployment/fedrec-app -n ${NAMESPACE} --to-revision=${REVISION}

echo "⏳ Waiting for rollback..."
kubectl rollout status deployment/fedrec-app -n ${NAMESPACE} --timeout=600s

echo "✅ Rollback complete!"
kubectl get pods -n ${NAMESPACE}
```

### **3. Health Check Script**
```bash
#!/bin/bash
# health-check.sh - Production health verification

set -e

NAMESPACE="fedrec-production"
BASE_URL="https://fedrec.yourdomain.com"

echo "🏥 Running FedRec health checks..."

# Check Kubernetes resources
echo "📋 Checking Kubernetes resources..."
kubectl get pods -n ${NAMESPACE} | grep -E "(Running|Ready)"
kubectl get services -n ${NAMESPACE}
kubectl get ingress -n ${NAMESPACE}

# Check application health
echo "🌐 Checking application health..."
HTTP_STATUS=$(curl -s -o /dev/null -w "%{http_code}" ${BASE_URL}/_stcore/health)
if [ ${HTTP_STATUS} -eq 200 ]; then
  echo "✅ Application health check passed"
else
  echo "❌ Application health check failed (HTTP ${HTTP_STATUS})"
  exit 1
fi

# Check database connections
echo "🗄️ Checking database connections..."
kubectl exec -n ${NAMESPACE} deployment/fedrec-app -- python -c "
import psycopg2
import pymongo
import redis

# Test PostgreSQL
try:
    conn = psycopg2.connect(host='postgres', database='fedrec', user='postgres', password='password')
    conn.close()
    print('✅ PostgreSQL connection successful')
except Exception as e:
    print(f'❌ PostgreSQL connection failed: {e}')
    exit(1)

# Test MongoDB
try:
    client = pymongo.MongoClient('mongodb://admin:password@mongodb:27017/')
    client.admin.command('ping')
    print('✅ MongoDB connection successful')
except Exception as e:
    print(f'❌ MongoDB connection failed: {e}')
    exit(1)

# Test Redis
try:
    r = redis.Redis(host='redis', port=6379, password='password')
    r.ping()
    print('✅ Redis connection successful')
except Exception as e:
    print(f'❌ Redis connection failed: {e}')
    exit(1)
"

# Check metrics endpoint
echo "📊 Checking metrics..."
METRICS_STATUS=$(curl -s -o /dev/null -w "%{http_code}" ${BASE_URL}:8000/metrics)
if [ ${METRICS_STATUS} -eq 200 ]; then
  echo "✅ Metrics endpoint accessible"
else
  echo "⚠️ Metrics endpoint not accessible (HTTP ${METRICS_STATUS})"
fi

echo "🎉 All health checks passed!"
```

---

## 📈 **SCALING CONFIGURATION**

### **1. Horizontal Pod Autoscaler**
```yaml
# k8s/hpa.yaml
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: fedrec-hpa
  namespace: fedrec-production
spec:
  scaleTargetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: fedrec-app
  minReplicas: 3
  maxReplicas: 20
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
  behavior:
    scaleDown:
      stabilizationWindowSeconds: 300
      policies:
      - type: Percent
        value: 10
        periodSeconds: 60
    scaleUp:
      stabilizationWindowSeconds: 60
      policies:
      - type: Percent
        value: 50
        periodSeconds: 60
```

### **2. Vertical Pod Autoscaler**
```yaml
# k8s/vpa.yaml
apiVersion: autoscaling.k8s.io/v1
kind: VerticalPodAutoscaler
metadata:
  name: fedrec-vpa
  namespace: fedrec-production
spec:
  targetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: fedrec-app
  updatePolicy:
    updateMode: "Auto"
  resourcePolicy:
    containerPolicies:
    - containerName: fedrec-app
      minAllowed:
        cpu: 100m
        memory: 256Mi
      maxAllowed:
        cpu: 2000m
        memory: 4Gi
```

---

## 🔄 **CI/CD PIPELINE**

### **1. GitHub Actions Workflow**
```yaml
# .github/workflows/deploy.yml
name: Deploy FedRec to Production

on:
  push:
    branches: [main]
  pull_request:
    branches: [main]

env:
  REGISTRY: ghcr.io
  IMAGE_NAME: ${{ github.repository }}

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
    - uses: actions/checkout@v3
    
    - name: Set up Python
      uses: actions/setup-python@v4
      with:
        python-version: '3.9'
    
    - name: Install dependencies
      run: |
        pip install -r requirements.txt
        pip install pytest pytest-cov
    
    - name: Run tests
      run: |
        pytest tests/ --cov=. --cov-report=xml
    
    - name: Upload coverage
      uses: codecov/codecov-action@v3

  build:
    needs: test
    runs-on: ubuntu-latest
    permissions:
      contents: read
      packages: write
    steps:
    - uses: actions/checkout@v3
    
    - name: Log in to Container Registry
      uses: docker/login-action@v2
      with:
        registry: ${{ env.REGISTRY }}
        username: ${{ github.actor }}
        password: ${{ secrets.GITHUB_TOKEN }}
    
    - name: Extract metadata
      id: meta
      uses: docker/metadata-action@v4
      with:
        images: ${{ env.REGISTRY }}/${{ env.IMAGE_NAME }}
        tags: |
          type=ref,event=branch
          type=ref,event=pr
          type=sha,prefix={{branch}}-
    
    - name: Build and push Docker image
      uses: docker/build-push-action@v4
      with:
        context: .
        push: true
        tags: ${{ steps.meta.outputs.tags }}
        labels: ${{ steps.meta.outputs.labels }}

  deploy:
    needs: build
    runs-on: ubuntu-latest
    if: github.ref == 'refs/heads/main'
    environment: production
    