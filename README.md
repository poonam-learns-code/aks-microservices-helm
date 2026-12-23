# Multi-Tier Microservices Deployment on AKS with Docker, ACR & Helm

This project demonstrates an end-to-end DevOps workflow for containerizing, storing, deploying, updating, and rolling back a **3-tier microservices application** on **Azure Kubernetes Service (AKS)** using **Docker**, **Azure Container Registry (ACR)**, and **Helm**.

The application consists of:
- **Frontend (Nginx):** Serves the web UI and reverse-proxies `/api/` requests to the internal backend service.
- **Backend API (Python Flask):** Exposes REST endpoints, returns the active application version (`v1` / `v2`), and increments the hit counter.
- **Database/Cache (Redis):** Persists the live visitor hit count across backend rolling updates.

---

## Architecture Diagram

```text
                        [ User Browser ]
                               │
                               ▼
              ┌─────────────────────────────────┐
              │   Azure LoadBalancer Service    │
              │     (frontend-service:80)       │
              └────────────────┬────────────────┘
                               │
                               ▼
┌────────────────────────────────────────────────────────────────┐
│          Azure Kubernetes Service (aks-microservices-cluster)  │
│          Namespace: microservices                              │
│                                                                │
│   ┌─────────────────┐   /api/    ┌─────────────────────────┐   │
│   │  Frontend Pod   │───────────▶│  Backend Service (CIP)  │   │
│   │     (Nginx)     │            │    backend-service:5000 │   │
│   └─────────────────┘            └────────────┬────────────┘   │
│                                               │                │
│                                               ▼                │
│   ┌─────────────────┐            ┌─────────────────────────┐   │
│   │  Redis Service  │◀───────────│      Backend Pod        │   │
│   │  redis-svc:6379 │            │   (Flask API v1 / v2)   │   │
│   └────────┬────────┘            └─────────────────────────┘   │
│            │                                                   │
│            ▼                                                   │
│   ┌─────────────────┐                                          │
│   │    Redis Pod    │                                          │
│   │  (redis:7-alp)  │                                          │
│   └─────────────────┘                                          │
└────────────────────────────────────────────────────────────────┘
                               ▲
                               │ (Image Pull)
                ┌──────────────┴──────────────┐
                │  Azure Container Registry   │
                │  acraksdemo6918.azurecr.io  │
                │  • backend-api:v1 / v2      │
                │  • frontend-ui:v1           │
                └─────────────────────────────┘
```

## Tech Stack & Azure Resources

| Component | Details |
| :--- | :--- |
| **Cloud Provider** | Microsoft Azure (`centralindia`) |
| **Resource Group** | `rg-aks-microservices` |
| **Container Registry** | `acraksdemo6918` (ACR) |
| **Kubernetes Cluster** | `aks-microservices-cluster` (AKS, `Standard_B2s_v2`) |
| **Containerization** | Docker (Multi-stage build for Python Flask backend) |
| **Package Manager** | Helm v3 (`charts/microservices-app`) |
| **Data Store** | Redis (`redis:7-alpine`) |
| **Reverse Proxy** | Nginx (ConfigMap-based routing) |

---

## Project Structure

```text
aks-microservices-helm/
├── backend/
│   ├── app.py
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/
│   ├── index.html
│   └── Dockerfile
├── charts/
│   └── microservices-app/
│       ├── Chart.yaml
│       ├── values.yaml
│       └── templates/
│           ├── backend.yaml
│           ├── frontend.yaml
│           └── redis.yaml
├── screenshots/
│   ├── 02-aks-node-ready.png
│   ├── 04-helm-pods-svc.png
│   ├── 05-live-app-v1.png
│   ├── 06-live-app-v2.png
│   └── 07-rollback-cleanup.png
└── README.md
```

---

## Step-by-Step Workflow

### 1. Build & Push Container Images to ACR
```powershell
docker build -t acraksdemo6918.azurecr.io/backend-api:v1 ./backend
docker build -t acraksdemo6918.azurecr.io/frontend-ui:v1 ./frontend
docker push acraksdemo6918.azurecr.io/backend-api:v1
docker push acraksdemo6918.azurecr.io/frontend-ui:v1
```

### 2. Provision AKS Cluster & Attach ACR
```powershell
az aks create `
  --resource-group rg-aks-microservices `
  --name aks-microservices-cluster `
  --node-count 1 `
  --node-vm-size Standard_B2s_v2 `
  --attach-acr acraksdemo6918 `
  --generate-ssh-keys

az aks get-credentials --resource-group rg-aks-microservices --name aks-microservices-cluster --overwrite-existing
kubectl get nodes
```

### 3. Deploy Application with Helm
```powershell
helm upgrade --install demo-app ./charts/microservices-app `
  --namespace microservices `
  --create-namespace

kubectl get pods -n microservices
kubectl get svc -n microservices
```

### 4. Rolling Update (`v1` → `v2`)
```powershell
docker build -t acraksdemo6918.azurecr.io/backend-api:v2 ./backend
docker push acraksdemo6918.azurecr.io/backend-api:v2

kubectl set image deployment/backend backend=acraksdemo6918.azurecr.io/backend-api:v2 -n microservices
kubectl set env deployment/backend APP_VERSION=v2 -n microservices
kubectl rollout status deployment/backend -n microservices
```

### 5. Instant Rollback (`v2` → `v1`) & Cleanup
```powershell
# Rollback to previous stable revision
kubectl rollout undo deployment/backend -n microservices
kubectl rollout history deployment/backend -n microservices

# Delete all Azure resources to prevent charges
az group delete --name rg-aks-microservices --yes --no-wait
```

---

## Screenshots

### 1. AKS Node Ready
![AKS Node Ready](screenshots/02-aks-node-ready.png)

### 2. Helm Deployment — Pods & LoadBalancer Service
![Pods and Services](screenshots/04-helm-pods-svc.png)

### 3. Live Application (`v1`)
![Live App v1](screenshots/05-live-app-v1.png)

### 4. Zero-Downtime Rollout (`v2` — Persistent Redis Hit Count)
![Live App v2](screenshots/06-live-app-v2.png)

### 5. Rollback Verification & Resource Cleanup
![Rollback and Cleanup](screenshots/07-rollback-cleanup.png)
