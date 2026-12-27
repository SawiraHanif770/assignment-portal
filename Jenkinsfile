
pipeline {
    agent {
        label 'linux-fa23-bse-024'
    }

    triggers {
        pollSCM('H/5 * * * *')
    }

    options {
        timestamps()
        disableConcurrentBuilds()
    }

    environment {
        IMAGE_NAME = 'assignment-portal'
        IMAGE_TAG = "${BUILD_NUMBER}"
        COMPOSE_PROJECT_NAME = 'assignment-portal'
    }

    stages {
        stage('Checkout') {
            steps {
                checkout scm
                echo 'Source code checked out successfully.'
            }
        }

        stage('Environment Check') {
            steps {
                sh '''
                    echo "Job: $JOB_NAME"
                    echo "Build: $BUILD_NUMBER"
                    echo "Agent: $NODE_NAME"
                    python3 --version
                    git --version
                    docker version
                    docker compose version
                '''
            }
        }

        stage('Build Docker Image') {
            steps {
                sh '''
                    docker build \
                      -t ${IMAGE_NAME}:${IMAGE_TAG} \
                      -t ${IMAGE_NAME}:latest .
                '''
            }
        }

        stage('Test with Docker') {
            steps {
                sh '''
                    set -e
                    mkdir -p reports

                    TEST_CONTAINER=$(docker create \
                      -e DATA_DIR=/tmp/test-data \
                      ${IMAGE_NAME}:${IMAGE_TAG} \
                      pytest -v --junitxml=/tmp/docker-junit.xml)

                    cleanup() {
                        docker rm -f "$TEST_CONTAINER" >/dev/null 2>&1 || true
                    }
                    trap cleanup EXIT

                    TEST_EXIT_CODE=0
                    docker start -a "$TEST_CONTAINER" || TEST_EXIT_CODE=$?

                    docker cp "$TEST_CONTAINER:/tmp/docker-junit.xml" \
                      reports/docker-junit.xml

                    exit "$TEST_EXIT_CODE"
                '''
            }
        }

        stage('Test with Compose') {
            steps {
                sh '''
                    set -e
                    mkdir -p reports
                    export IMAGE_TAG=${IMAGE_TAG}

                    docker compose --profile testing build test

                    TEST_CONTAINER=$(docker compose \
                      --profile testing run -d test)

                    cleanup() {
                        docker rm -f "$TEST_CONTAINER" >/dev/null 2>&1 || true
                    }
                    trap cleanup EXIT

                    docker wait "$TEST_CONTAINER" >/dev/null

                    EXIT_CODE=$(docker inspect \
                      -f '{{.State.ExitCode}}' "$TEST_CONTAINER")

                    docker cp "$TEST_CONTAINER:/app/test-results/compose-junit.xml" \
                      reports/compose-junit.xml

                    docker logs "$TEST_CONTAINER"

                    exit "$EXIT_CODE"
                '''
            }
        }

        stage('Push Image to Docker Hub') {
            steps {
                withCredentials([
                    usernamePassword(
                        credentialsId: 'dockerhub-creds',
                        usernameVariable: 'DOCKERHUB_USERNAME',
                        passwordVariable: 'DOCKERHUB_PASSWORD'
                    )
                ]) {
                    sh '''
                        set -e

                        COMMIT_SHA=$(git rev-parse HEAD)
                        DOCKERHUB_IMAGE="sawira756/assignment-portal"

                        docker tag \
                          ${IMAGE_NAME}:${IMAGE_TAG} \
                          ${DOCKERHUB_IMAGE}:${COMMIT_SHA}

                        printf '%s' "$DOCKERHUB_PASSWORD" | \
                          docker login \
                            --username "$DOCKERHUB_USERNAME" \
                            --password-stdin >/dev/null

                        docker push ${DOCKERHUB_IMAGE}:${COMMIT_SHA}

                        docker logout >/dev/null 2>&1 || true

                        echo "Docker Hub image pushed successfully."
                        echo "Image: ${DOCKERHUB_IMAGE}:${COMMIT_SHA}"
                    '''
                }
            }
        }


        stage('Deploy') {
            steps {
                sh '''
                    export IMAGE_TAG=${IMAGE_TAG}

                    docker compose up -d \
                      --no-build \
                      --no-deps portal

                    docker compose ps
                '''
                echo 'Deployment completed successfully.'
            }
        }
        stage('Health Check') {
            steps {
                sh '''
                    set -e
                    export IMAGE_TAG=${IMAGE_TAG}

                    PORTAL_CONTAINER=$(docker compose ps -q portal)

                    if [ -z "$PORTAL_CONTAINER" ]; then
                        echo "Portal container not found."
                        exit 1
                    fi

                    ATTEMPTS=30

                    for i in $(seq 1 "$ATTEMPTS"); do
                        STATUS=$(docker inspect -f '{{.State.Health.Status}}' "$PORTAL_CONTAINER" 2>/dev/null || echo "missing")

                        echo "Health status: $STATUS (attempt $i/$ATTEMPTS)"

                        if [ "$STATUS" = "healthy" ]; then
                            docker exec "$PORTAL_CONTAINER" python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:5000/', timeout=3)"
                            echo "Portal is healthy and HTTP request succeeded."
                            exit 0
                        fi

                        if [ "$STATUS" = "unhealthy" ]; then
                            docker inspect "$PORTAL_CONTAINER" --format '{{json .State.Health}}'
                            exit 1
                        fi

                        sleep 2
                    done

                    echo "Portal did not become healthy in time."
                    exit 1
                '''
            }
        }
    }

    post {
        always {
            script {
                junit(
                    testResults: 'reports/*-junit.xml',
                    allowEmptyResults: true
                )
            }
            echo 'Pipeline execution completed.'
        }
    }
}
