# Assignment Submission Portal - DevOps Lab

## 1. Project Overview

A Flask-based Assignment Submission Portal developed for the DevOps Lab Final Examination. The application accepts student assignment submissions and stores them persistently using Docker volumes.

The project demonstrates containerization, automated testing, CI/CD, deployment, data persistence, Docker Hub image publishing, and application health monitoring.

## 2. Technologies Used

- Python and Flask
- Pytest
- Docker
- Docker Compose
- Jenkins Pipeline
- Git and GitHub
- Docker Hub
- GitHub Webhooks

## 3. Requirements Implemented

1. **Assignment Portal:** Flask application that accepts student details and assignment submission URLs.
2. **Automated Tests:** Pytest tests for valid submissions, missing registration numbers, and invalid URLs.
3. **Docker:** Application packaged into a Docker image.
4. **Persistent Storage:** Docker named volume stores submission data.
5. **Docker Compose:** Application deployment using Compose.
6. **Jenkins CI/CD:** Pipeline builds the image, runs tests, pushes the image to Docker Hub, and deploys the application.
7. **GitHub Webhook:** Automatically triggers Jenkins when changes are pushed.
8. **Failure Demonstration:** An intentional defect was introduced, tested, and corrected.
9. **Health Monitoring:** Docker Compose health check verifies application availability, and Jenkins verifies an HTTP response.

## 4. Requirements

- Python
- Git
- Docker Desktop
- Jenkins (for CI/CD execution)

## 5. Run Locally Without Docker

Install dependencies:

```bash
pip install -r requirements.txt
```

Start the application:

```bash
python app.py
```

Open in browser:

```text
http://localhost:5000
```

Run automated tests:

```bash
python -m pytest -v
```

Start the local test report receiver separately:

```bash
python receiver.py
```

## 6. Run Using Docker

Build the Docker image:

```bash
docker build -t assignment-portal:local .
```

Create a persistent volume:

```bash
docker volume create assignment-portal-data
```

Run the container:

```bash
docker run -d --name assignment-portal -p 5000:5000 -e DATA_DIR=/app/data -e PORT=5000 -v assignment-portal-data:/app/data assignment-portal:local
```

Open:

```text
http://localhost:5000
```

Check running containers:

```bash
docker ps
```

Inspect the persistent volume:

```bash
docker volume inspect assignment-portal-data
```

Stop and remove the container:

```bash
docker stop assignment-portal
docker rm assignment-portal
```

The named volume remains available after container removal, so previously saved submissions can be accessed by a new container using the same volume.

## 7. Run Using Docker Compose

Build and start the application:

```bash
docker compose up -d --build
```

Open:

```text
http://localhost:5000
```

Check container status:

```bash
docker compose ps
```

View application logs:

```bash
docker compose logs -f portal
```

Validate Compose configuration:

```bash
docker compose config
```

Stop the application:

```bash
docker compose down
```

**Important:** Do not use `docker compose down -v` if you want to preserve submission data.

## 8. Verify Persistent Data

List Docker volumes:

```bash
docker volume ls
```

Inspect the application volume:

```bash
docker volume inspect assignment-portal_portal-data
```

The same named volume should remain available after container recreation and redeployment.

## 9. Health Check Verification

The Docker Compose service includes a health check that sends an HTTP request to the Flask application.

Check health status:

```bash
docker compose ps
```

Inspect container health:

```bash
docker inspect assignment-portal-portal-1 --format '{{.State.Health.Status}}'
```

Expected status:

```text
healthy
```

The Jenkins Health Check stage waits for the application to become healthy and verifies an HTTP response. The pipeline fails if the application does not become healthy within the configured time.

## 10. Docker Hub Image

Public Docker Hub repository:

https://hub.docker.com/r/sawira756/assignment-portal

Docker Hub tags:

https://hub.docker.com/r/sawira756/assignment-portal/tags

The Jenkins pipeline publishes Docker images using Git commit SHA tags.

Example:

```bash id="e1jj0p"
docker pull sawira756/assignment-portal:4764b895c98d56737dba594f6d3e8fb2b7500d6a
```

Run the published image:

```bash id="gr89xw"
docker run -d --name assignment-portal -p 5000:5000 -e DATA_DIR=/app/data -e PORT=5000 -v assignment-portal-data:/app/data sawira756/assignment-portal:4764b895c98d56737dba594f6d3e8fb2b7500d6a
```

## 11. Jenkins CI/CD Pipeline

Jenkins job:

```text id="pqq2nu"
assignment-portal-fa23-bse-024
```

Jenkins URL:

http://localhost:8082/

GitHub repository:

https://github.com/SawiraHanif770/assignment-portal

The pipeline performs these stages:

1. Checkout source code from GitHub.
2. Check the build environment.
3. Build the Docker image.
4. Run automated tests using Docker.
5. Run automated tests using Docker Compose.
6. Push a commit-specific image tag to Docker Hub using Jenkins credentials.
7. Deploy the application using Docker Compose.
8. Wait for the application health check and verify HTTP availability.

GitHub webhook integration automatically triggers the Jenkins pipeline when changes are pushed.

## 12. Test Reports

Run automated tests:

```bash id="o9ccy1"
python -m pytest -v
```

The project also includes a local HTTP receiver that can save incoming test reports as:

```text id="nd1ay6"
test-report.json
```

## 13. GitHub Repository

https://github.com/SawiraHanif770/assignment-portal

## 14. Final Submission

The repository contains the Flask application, test cases, Dockerfile, Docker Compose configuration, Jenkins pipeline, GitHub Actions workflow, and project documentation.