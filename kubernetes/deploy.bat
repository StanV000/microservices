@echo off
REM Kubernetes Deployment Script for Windows PowerShell

echo ================================================
echo Kubernetes Microservices Deployment
echo ================================================
echo.

set NAMESPACE=microservices

REM Check if kubectl is available
kubectl --version >nul 2>&1
if errorlevel 1 (
    echo Error: kubectl not found. Please install kubectl.
    pause
    exit /b 1
)

echo Checking cluster connection...
kubectl cluster-info >nul 2>&1
if errorlevel 1 (
    echo Error: Cannot connect to Kubernetes cluster
    pause
    exit /b 1
)

echo.
echo Deploying microservices with kustomize...
kubectl apply -k kubernetes/

echo.
echo Waiting for deployments to be ready...
echo (This may take 1-2 minutes)
echo.

echo Waiting for rabbitmq...
kubectl rollout status deployment/rabbitmq -n %NAMESPACE% --timeout=120s

echo Waiting for gateway...
kubectl rollout status deployment/gateway -n %NAMESPACE% --timeout=120s

echo Waiting for booking-service...
kubectl rollout status deployment/booking-service -n %NAMESPACE% --timeout=120s

echo.
echo ================================================
echo Deployment Status
echo ================================================
echo.
echo Pods:
kubectl get pods -n %NAMESPACE%
echo.
echo Services:
kubectl get svc -n %NAMESPACE%
echo.

echo ================================================
echo Port Forwarding Commands (run in new terminals)
echo ================================================
echo.
echo Gateway (port 8000):
echo   kubectl port-forward svc/gateway-service 8000:8000 -n %NAMESPACE%
echo.
echo RabbitMQ Management (port 15672):
echo   kubectl port-forward svc/rabbitmq-service 15672:15672 -n %NAMESPACE%
echo.

echo ================================================
echo Test Commands (after port-forward)
echo ================================================
echo.
echo curl http://localhost:8000/
echo curl http://localhost:8001/events
echo curl -X POST "http://localhost:8002/book?event_id=E1^&tickets=2"
echo.

echo Deployment complete!
pause



sV