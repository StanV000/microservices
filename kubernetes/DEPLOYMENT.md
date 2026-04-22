# Kubernetes Deployment Guide

## Prerequisites

- Docker images built and available:
  - `event-service:latest`
  - `booking-service:latest`
  - `payment-service:latest`
  - `notification-service:latest`
  - `log-service:latest`
  - `gateway:latest`

- Kubernetes cluster running (minikube, kind, or cloud provider)
- kubectl installed and configured
- Helm (optional, for advanced deployments)

## Files Overview

```
kubernetes/
├── namespace.yml                      # Creates microservices namespace
├── configmap.yml                      # Environment variables (RabbitMQ host)
├── rabbitmq-deployment.yml            # RabbitMQ message broker
├── rabbitmq-service.yml               # RabbitMQ service
├── event-service-deployment.yml       # Event service (2 replicas)
├── event-service-service.yml          # Event service ClusterIP
├── booking-service-deployment.yml     # Booking service (2 replicas)
├── booking-service-service.yml        # Booking service ClusterIP
├── payment-service-deployment.yml     # Payment service (async consumer)
├── payment-service-service.yml        # Payment service ClusterIP
├── notification-service-deployment.yml # Notification service (async consumer)
├── notification-service-service.yml   # Notification service ClusterIP
├── log-service-deployment.yml         # Log service (centralized logging)
├── log-service-service.yml            # Log service ClusterIP
├── gateway-deployment.yml             # API Gateway (2 replicas)
├── gateway-service.yml                # Gateway LoadBalancer
├── kustomization.yml                  # Unified deployment manifest
├── deploy.bat                         # Windows deployment script
├── deploy.sh                          # Linux deployment script
├── DEPLOYMENT.md                      # This deployment guide
└── QUICK-REFERENCE.md                 # Quick reference guide
```

## Deployment Methods

### Option 1: Deploy All at Once (Recommended)

```bash
# Deploy everything with kustomize
kubectl apply -k kubernetes/

# Wait for deployment
kubectl rollout status deployment/rabbitmq -n microservices
kubectl rollout status deployment/event-service -n microservices
kubectl rollout status deployment/booking-service -n microservices
kubectl rollout status deployment/log-service -n microservices
kubectl rollout status deployment/gateway -n microservices
```

### Option 2: Deploy Individually

```bash
# Create namespace first
kubectl apply -f kubernetes/namespace.yml

# Create ConfigMap
kubectl apply -f kubernetes/configmap.yml

# Deploy RabbitMQ (wait for it to be ready)
kubectl apply -f kubernetes/rabbitmq-deployment.yml
kubectl apply -f kubernetes/rabbitmq-service.yml
kubectl wait --for=condition=ready pod -l app=rabbitmq -n microservices --timeout=60s

# Deploy other services
kubectl apply -f kubernetes/event-service-deployment.yml
kubectl apply -f kubernetes/event-service-service.yml
kubectl apply -f kubernetes/booking-service-deployment.yml
kubectl apply -f kubernetes/booking-service-service.yml
kubectl apply -f kubernetes/payment-service-deployment.yml
kubectl apply -f kubernetes/payment-service-service.yml
kubectl apply -f kubernetes/notification-service-deployment.yml
kubectl apply -f kubernetes/notification-service-service.yml
kubectl apply -f kubernetes/log-service-deployment.yml
kubectl apply -f kubernetes/log-service-service.yml
kubectl apply -f kubernetes/gateway-deployment.yml
kubectl apply -f kubernetes/gateway-service.yml
```

### Option 3: Manual Build and Deploy

```bash
# Build Docker images
docker build -f services/event-service.Dockerfile -t event-service:latest .
docker build -f services/booking-service.Dockerfile -t booking-service:latest .
docker build -f services/payment-service.Dockerfile -t payment-service:latest .
docker build -f services/notification-service.Dockerfile -t notification-service:latest .
docker build -f Dockerfile.gateway -t gateway:latest .

# Push to registry (optional)
docker tag event-service:latest your-registry/event-service:latest
docker push your-registry/event-service:latest
# ... repeat for other services

# Then deploy
kubectl apply -k kubernetes/
```

## Verification Commands

```bash
# Check namespace
kubectl get ns

# Check all pods in microservices namespace
kubectl get pods -n microservices

# Check services
kubectl get svc -n microservices

# Check deployments
kubectl get deployments -n microservices

# Check RabbitMQ status
kubectl describe pod -l app=rabbitmq -n microservices

# View logs from a service
kubectl logs -f deployment/booking-service -n microservices

# Port forward to access locally
kubectl port-forward svc/gateway-service 8000:8000 -n microservices

# Check HPA if configured
kubectl get hpa -n microservices
```

## Testing the Deployment

### 1. Port Forward to Gateway
```bash
kubectl port-forward svc/gateway-service 8000:8000 -n microservices
```

### 2. In Another Terminal, Test Endpoints
```bash
# Health check
curl http://localhost:8000/

# Get events
curl http://localhost:8001/events

# Create a booking
curl -X POST "http://localhost:8002/book?event_id=E1&tickets=2"

# Check booking status
curl http://localhost:8000/bookings
```

### 3. Check RabbitMQ Management UI
```bash
kubectl port-forward svc/rabbitmq-service 15672:15672 -n microservices
```
Then open http://localhost:15672 (guest/guest)

### 4. View Service-to-Service Communication
```bash
# See booking service logs processing payment responses
kubectl logs -f deployment/booking-service -n microservices

# See payment service processing tickets
kubectl logs -f deployment/payment-service -n microservices

# See notification service handling confirmations
kubectl logs -f deployment/notification-service -n microservices
```

## Scaling Services

```bash
# Scale booking service to 3 replicas
kubectl scale deployment/booking-service --replicas=3 -n microservices

# Check scaled deployment
kubectl get pods -l app=booking-service -n microservices

# Auto-scaling (requires metrics-server)
kubectl autoscale deployment/booking-service --min=2 --max=4 --cpu-percent=80 -n microservices
```

## Troubleshooting

### Pods not starting
```bash
# Check pod status
kubectl describe pod <pod-name> -n microservices

# Check logs
kubectl logs <pod-name> -n microservices
```

### Services not communicating
```bash
# Test DNS resolution
kubectl run -it --rm debug --image=busybox --restart=Never -n microservices -- sh
# Inside the shell:
nslookup rabbitmq-service
nslookup booking-service

# Check ConfigMap
kubectl get configmap -n microservices
kubectl describe configmap microservices-config -n microservices
```

### RabbitMQ connection issues
```bash
# Check RabbitMQ logs
kubectl logs -f deployment/rabbitmq -n microservices

# Verify RabbitMQ is ready
kubectl get pod -l app=rabbitmq -n microservices -o jsonpath='{.items[0].status.conditions[?(@.type=="Ready")].status}'
```

## Cleanup

```bash
# Delete all resources in the namespace
kubectl delete namespace microservices

# OR delete individual resources
kubectl delete -k kubernetes/
```

## Production Considerations

1. **Image Registry**: Use private registry for production
2. **Resource Limits**: Adjust based on your cluster capacity
3. **HA RabbitMQ**: Use RabbitMQ cluster for high availability
4. **Persistent Storage**: Add PVC for RabbitMQ durability
5. **Ingress**: Replace LoadBalancer with Ingress for production
6. **Health Checks**: Customize probes based on service startup time
7. **Monitoring**: Add Prometheus/Grafana ServiceMonitor CRDs
8. **Secrets**: Use Kubernetes Secrets for sensitive data
