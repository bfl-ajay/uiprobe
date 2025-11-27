# 🔧 Deployment Troubleshooting Guide

## ImagePullBackOff Error

If you're getting `ImagePullBackOff` error, follow these steps:

### 1. Check Image Tag

The deployment YAML uses a placeholder `#{Build.BuildNumber}#` that needs to be replaced with an actual image tag.

**Option A: Replace in YAML before deploying**
```bash
# Replace the placeholder with actual build number
sed -i "s|#{Build.BuildNumber}#|1.0.123|g" uiprobe-dev.yaml
kubectl apply -f uiprobe-dev.yaml
```

**Option B: Use kubectl set image**
```bash
kubectl set image deployment/uiprobe uiprobe=bflsuperappacr.azurecr.io/hoz-pyt-uiprobe:1.0.123 -n ingress-nginx
```

### 2. Create Registry Secret

Azure Container Registry requires authentication. Create the secret:

```bash
kubectl create secret docker-registry uiprobe-registry-secret \
  --docker-server=bflsuperappacr.azurecr.io \
  --docker-username=<ACR_USERNAME> \
  --docker-password=<ACR_PASSWORD> \
  --namespace=ingress-nginx
```

**Get ACR credentials:**
```bash
# If using Azure CLI
az acr credential show --name bflsuperappacr

# Or from Azure Portal:
# Container Registry > Access keys > Enable Admin user > Copy username/password
```

### 3. Verify Image Exists

Check if the image exists in the registry:

```bash
# List images in ACR
az acr repository list --name bflsuperappacr

# List tags for specific image
az acr repository show-tags --name bflsuperappacr --repository hoz-pyt-uiprobe
```

### 4. Check Pod Status

```bash
# Get pod status
kubectl get pods -n ingress-nginx | grep uiprobe

# Describe pod for detailed error
kubectl describe pod <pod-name> -n ingress-nginx

# Check pod logs
kubectl logs <pod-name> -n ingress-nginx
```

### 5. Verify Secret

```bash
# Check if secret exists
kubectl get secret uiprobe-registry-secret -n ingress-nginx

# Verify secret details
kubectl describe secret uiprobe-registry-secret -n ingress-nginx
```

### 6. Common Issues and Solutions

#### Issue: Secret not found
```bash
# Error: secrets "uiprobe-registry-secret" not found
# Solution: Create the secret (see step 2)
```

#### Issue: Wrong image tag
```bash
# Error: manifest unknown
# Solution: Verify image tag exists in registry
az acr repository show-tags --name bflsuperappacr --repository hoz-pyt-uiprobe
```

#### Issue: Authentication failed
```bash
# Error: unauthorized: authentication required
# Solution: Verify ACR credentials and recreate secret
```

#### Issue: Network connectivity
```bash
# Error: failed to pull image
# Solution: Check if cluster can reach ACR
# - Verify network policies
# - Check firewall rules
# - Ensure ACR is accessible from cluster nodes
```

### 7. Quick Fix Script

```bash
#!/bin/bash
# Quick fix for ImagePullBackOff

NAMESPACE="ingress-nginx"
IMAGE_TAG="1.0.123"  # Replace with actual tag
ACR_SERVER="bflsuperappacr.azurecr.io"
ACR_USERNAME="<YOUR_USERNAME>"
ACR_PASSWORD="<YOUR_PASSWORD>"

# Create secret
kubectl create secret docker-registry uiprobe-registry-secret \
  --docker-server=$ACR_SERVER \
  --docker-username=$ACR_USERNAME \
  --docker-password=$ACR_PASSWORD \
  --namespace=$NAMESPACE \
  --dry-run=client -o yaml | kubectl apply -f -

# Update image tag
sed -i "s|#{Build.BuildNumber}#|$IMAGE_TAG|g" uiprobe-dev.yaml

# Apply deployment
kubectl apply -f uiprobe-dev.yaml

# Check status
kubectl get pods -n $NAMESPACE -w
```

### 8. Alternative: Use Public Image or Local Build

If you can't access ACR, you can:

**Option A: Build and push to a different registry**
```bash
docker build -t your-registry/hoz-pyt-uiprobe:latest .
docker push your-registry/hoz-pyt-uiprobe:latest
```

**Option B: Use imagePullPolicy: Never (for local testing)**
```yaml
imagePullPolicy: Never  # Only works if image exists locally on nodes
```

### 9. Verify Deployment

After fixing the issue, verify deployment:

```bash
# Check deployment status
kubectl get deployment uiprobe -n ingress-nginx

# Check pod status
kubectl get pods -n ingress-nginx -l app=uiprobe

# Check service
kubectl get svc uiprobe-svc -n ingress-nginx

# Test connectivity
kubectl port-forward svc/uiprobe-svc 8000:8000 -n ingress-nginx
# Then open http://localhost:8000
```

## Additional Resources

- [Kubernetes ImagePullBackOff Troubleshooting](https://kubernetes.io/docs/tasks/debug/debug-application/debug-running-pod/#imagepullbackoff)
- [Azure Container Registry Authentication](https://docs.microsoft.com/en-us/azure/container-registry/container-registry-authentication)
- [Kubernetes Secrets](https://kubernetes.io/docs/concepts/configuration/secret/)

