#!/bin/bash

# TimeBox SaaS Deployment Script
# This script deploys the TimeBox application to Kubernetes

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Configuration
NAMESPACE="timebox"
REGISTRY="registry.gitlab.com/your-username/timebox-saas"
IMAGE_TAG=${1:-latest}

echo -e "${GREEN}🚀 Starting TimeBox SaaS Deployment${NC}"
echo -e "${YELLOW}Image Tag: ${IMAGE_TAG}${NC}"
echo -e "${YELLOW}Namespace: ${NAMESPACE}${NC}"

# Check if kubectl is available
if ! command -v kubectl &> /dev/null; then
    echo -e "${RED}❌ kubectl is not installed or not in PATH${NC}"
    exit 1
fi

# Check if we can connect to the cluster
if ! kubectl cluster-info &> /dev/null; then
    echo -e "${RED}❌ Cannot connect to Kubernetes cluster${NC}"
    exit 1
fi

echo -e "${GREEN}✅ Kubernetes cluster connection verified${NC}"

# Create namespace if it doesn't exist
echo -e "${YELLOW}📦 Creating namespace...${NC}"
kubectl apply -f infrastructure/kubernetes/namespace.yaml

# Apply ConfigMaps and Secrets
echo -e "${YELLOW}⚙️  Applying configuration...${NC}"
kubectl apply -f infrastructure/kubernetes/configmap.yaml

# Update image tags in deployment files
echo -e "${YELLOW}🏷️  Updating image tags...${NC}"
sed -i.bak "s|timebox/users-service:latest|${REGISTRY}/users-service:${IMAGE_TAG}|g" infrastructure/kubernetes/users-service.yaml
sed -i.bak "s|timebox/scheduling-service:latest|${REGISTRY}/scheduling-service:${IMAGE_TAG}|g" infrastructure/kubernetes/scheduling-service.yaml
sed -i.bak "s|timebox/payments-service:latest|${REGISTRY}/payments-service:${IMAGE_TAG}|g" infrastructure/kubernetes/payments-service.yaml
sed -i.bak "s|timebox/notifications-service:latest|${REGISTRY}/notifications-service:${IMAGE_TAG}|g" infrastructure/kubernetes/notifications-service.yaml
sed -i.bak "s|timebox/chatbot-service:latest|${REGISTRY}/chatbot-service:${IMAGE_TAG}|g" infrastructure/kubernetes/chatbot-service.yaml
sed -i.bak "s|timebox/frontend:latest|${REGISTRY}/frontend:${IMAGE_TAG}|g" infrastructure/kubernetes/frontend.yaml

# Deploy services
echo -e "${YELLOW}🚀 Deploying services...${NC}"

services=("users-service" "scheduling-service" "payments-service" "notifications-service" "chatbot-service" "frontend" "nginx")

for service in "${services[@]}"; do
    echo -e "${YELLOW}Deploying ${service}...${NC}"
    kubectl apply -f infrastructure/kubernetes/${service}.yaml
done

# Wait for deployments to be ready
echo -e "${YELLOW}⏳ Waiting for deployments to be ready...${NC}"

for service in "${services[@]}"; do
    echo -e "${YELLOW}Waiting for ${service}...${NC}"
    kubectl rollout status deployment/${service} -n ${NAMESPACE} --timeout=300s
    if [ $? -eq 0 ]; then
        echo -e "${GREEN}✅ ${service} is ready${NC}"
    else
        echo -e "${RED}❌ ${service} failed to deploy${NC}"
        exit 1
    fi
done

# Restore original files
echo -e "${YELLOW}🔄 Restoring original deployment files...${NC}"
for service in "${services[@]}"; do
    if [ -f "infrastructure/kubernetes/${service}.yaml.bak" ]; then
        mv "infrastructure/kubernetes/${service}.yaml.bak" "infrastructure/kubernetes/${service}.yaml"
    fi
done

# Get service information
echo -e "${GREEN}📋 Deployment Summary${NC}"
echo -e "${YELLOW}Namespace: ${NAMESPACE}${NC}"
kubectl get pods -n ${NAMESPACE}
echo ""
kubectl get services -n ${NAMESPACE}
echo ""

# Get ingress information
if kubectl get ingress timebox-ingress -n ${NAMESPACE} &> /dev/null; then
    echo -e "${GREEN}🌐 Ingress Information${NC}"
    kubectl get ingress timebox-ingress -n ${NAMESPACE}
    echo ""
fi

# Get LoadBalancer IP if available
LB_IP=$(kubectl get service nginx -n ${NAMESPACE} -o jsonpath='{.status.loadBalancer.ingress[0].ip}' 2>/dev/null)
if [ ! -z "$LB_IP" ]; then
    echo -e "${GREEN}🌍 Application URL: http://${LB_IP}${NC}"
else
    echo -e "${YELLOW}💡 To access the application locally, run:${NC}"
    echo -e "${YELLOW}   kubectl port-forward service/nginx 8080:80 -n ${NAMESPACE}${NC}"
    echo -e "${YELLOW}   Then visit: http://localhost:8080${NC}"
fi

echo -e "${GREEN}🎉 Deployment completed successfully!${NC}"

