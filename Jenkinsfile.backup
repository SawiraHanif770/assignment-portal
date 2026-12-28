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
                    echo "Workspace: $WORKSPACE"
                    python3 --version
                    git --version
                '''
            }
        }

        stage('Install Dependencies') {
            steps {
                sh '''
                    python3 -m venv .venv
                    .venv/bin/python -m pip install --upgrade pip
                    .venv/bin/python -m pip install -r requirements.txt
                '''
            }
        }

        stage('Test') {
            steps {
                script {
                    sh 'mkdir -p reports'

                    int testExitCode = sh(
                        returnStatus: true,
                        script: '.venv/bin/python -m pytest -v --junitxml=reports/junit.xml'
                    )

                    env.TEST_EXIT_CODE = "${testExitCode}"

                    if (testExitCode != 0) {
                        currentBuild.result = 'FAILURE'
                        echo 'One or more tests failed. Report generation will continue.'
                    } else {
                        echo 'All tests passed.'
                    }
                }
            }
        }

        stage('Generate Report') {
            steps {
                sh '''
                    python3 - <<'PY'
import xml.etree.ElementTree as ET
import json
import os

root = ET.parse('reports/junit.xml').getroot()

if root.tag == 'testsuite':
    suites = [root]
else:
    suites = root.findall('testsuite')

total = sum(int(s.get('tests', 0)) for s in suites)
failures = sum(int(s.get('failures', 0)) for s in suites)
errors = sum(int(s.get('errors', 0)) for s in suites)
skipped = sum(int(s.get('skipped', 0)) for s in suites)

failed = failures + errors
passed = total - failed - skipped

report = {
    "job_name": os.environ.get("JOB_NAME"),
    "build_number": os.environ.get("BUILD_NUMBER"),
    "agent_name": os.environ.get("NODE_NAME"),
    "total_tests": total,
    "passed": passed,
    "failed": failed,
    "skipped": skipped,
    "result": "SUCCESS" if os.environ.get("TEST_EXIT_CODE") == "0" else "FAILURE"
}

os.makedirs('reports', exist_ok=True)

with open('reports/test-report.json', 'w') as file:
    json.dump(report, file, indent=4)

print(json.dumps(report, indent=4))
PY
                '''
            }
        }

        stage('Archive Artifacts') {
            steps {
                archiveArtifacts artifacts: 'reports/**', allowEmptyArchive: false
            }
        }

        stage('Send Report') {
            steps {
                sh '''
                    curl --fail --silent --show-error \
                        --retry 5 --retry-delay 2 --retry-connrefused \
                        -X POST \
                        -H "Content-Type: application/json" \
                        --data-binary @reports/test-report.json \
                        http://host.docker.internal:5001/report
                '''
            }
        }
    }
}
