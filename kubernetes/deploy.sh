#!/bin/bash
# Quick deployment and testing script for Kubernetes

set -e

NAMESPACE="microservices"
echo "================================================"
echo "Kubernetes Microservices Deployment Script"
echo "================================================"
echo ""

# Function to check if kubectl is available
check_kubectl() {
    if ! command -v kubectl &> /dev/null; then
        echo "❌ kubectl not found. Please install kubectl first."
        exit 1
    fi
    echo "✓ kubectl is available"
}

# Function to check if cluster is accessible
check_cluster() {
    if ! kubectl cluster-info &> /dev/null; then
        echo "❌ Cannot connect to Kubernetes cluster. Make sure cluster is running."
        exit 1
    fi
    echo "✓ Kubernetes cluster is accessible"
}

# Function to deploy using kustomize
deploy() {
    echo ""
    echo "Deploying with kustomize..."
    kubectl apply -k kubernetes/
    echo "✓ Deployment configured"
}

# Function to wait for deployments
wait_for_deployment() {
    local deployment=$1
    echo ""
    echo "Waiting for $deployment to be ready..."
    kubectl rollout status deployment/$deployment -n $NAMESPACE --timeout=120s
    echo "✓ $deployment is ready"
}

# Function to show status
show_status() {
    echo ""
    echo "================================================"
    echo "Deployment Status"
    echo "================================================"
    echo ""
    echo "Pods:"
    kubectl get pods -n $NAMESPACE
    echo ""
    echo "Services:"
    kubectl get svc -n $NAMESPACE
    echo ""
    echo "Deployments:"
    kubectl get deployments -n $NAMESPACE
}

# Function to port forward
port_forward() {
    echo ""
    echo "================================================"
    echo "Port Forwarding"
    echo "================================================"
    echo ""
    echo "To access the gateway, run in another terminal:"
    echo "  kubectl port-forward svc/gateway-service 8000:8000 -n $NAMESPACE"
    echo ""
    echo "To access RabbitMQ Management UI:"
    echo "  kubectl port-forward svc/rabbitmq-service 15672:15672 -n $NAMESPACE"
    echo "  Then visit http://localhost:15672 (guest/guest)"
}

# Function to show test commands
show_tests() {
    echo ""
    echo "================================================"
    echo "Test Commands (after port-forward)"
    echo "================================================"
    echo ""
    echo "# Health check"
    echo "curl http://localhost:8000/"
    echo ""
    echo "# Get events"
    echo "curl http://localhost:8001/events"
    echo ""
    echo "# Create booking"
    echo "curl -X POST \"http://localhost:8002/book?event_id=E1&tickets=2\""
    echo ""
    echo "# Check booking status"
    echo "curl http://localhost:8000/bookings"
    echo ""
    echo "# View booking logs"
    echo "kubectl logs -f deployment/booking-service -n $NAMESPACE"
    echo "kubectl logs -f deployment/payment-service -n $NAMESPACE"
    echo "kubectl logs -f deployment/notification-service -n $NAMESPACE"
}

# Function to cleanup
cleanup() {
    echo ""
    echo "Cleaning up..."
    kubectl delete namespace $NAMESPACE
    echo "✓ Cleanup complete"
}

# Main execution
echo ""
check_kubectl
check_cluster

# Parse arguments
case "${1:-deploy}" in
    deploy)
        deploy
        wait_for_deployment "rabbitmq"
        wait_for_deployment "gateway"
        wait_for_deployment "booking-service"
        show_status
        port_forward
        show_tests
        ;;
    status)
        show_status
        ;;
    logs)
        echo "Showing gateway logs..."
        kubectl logs -f deployment/gateway -n $NAMESPACE
        ;;
    test)
        show_tests
        ;;
    cleanup)
        cleanup
        ;;
    *)
        echo "Usage: $0 {deploy|status|logs|test|cleanup}"
        echo ""
        echo "Commands:"
        echo "  deploy   - Deploy all services (default)"
        echo "  status   - Show deployment status"
        echo "  logs     - Show gateway logs"
        echo "  test     - Show test commands"
        echo "  cleanup  - Delete all resources"
        exit 1
        ;;
esac

echo ""
echo "Done!"
