pipeline {
    agent { label 'fa23-bse-032-linux' }

    triggers {
        pollSCM('H/2 * * * *')
    }

    options {
        buildDiscarder(logRotator(numToKeepStr: '20'))
    }

    environment {
        REPORT_URL = 'http://host.docker.internal:5001/report'
    }

    stages {
        stage('Checkout') {
            steps {
                checkout scm
                sh 'git log -1 --oneline'
            }
        }

        stage('Environment Check') {
            steps {
                echo "Job name     : ${env.JOB_NAME}"
                echo "Build number : ${env.BUILD_NUMBER}"
                echo "Agent name   : ${env.NODE_NAME}"
                sh 'python3 --version && pwd'
            }
        }

        stage('Install Dependencies') {
            steps {
                sh '''
                    python3 -m venv .venv
                    .venv/bin/pip install --upgrade pip
                    .venv/bin/pip install -r requirements.txt pytest
                '''
            }
        }

        stage('Test') {
            steps {
                // A failed test marks the build FAILED but the pipeline continues,
                // so the report is still generated, archived and sent.
                catchError(buildResult: 'FAILURE', stageResult: 'FAILURE') {
                    sh '''
                        mkdir -p reports
                        .venv/bin/python -m pytest -v --junitxml=reports/junit.xml
                    '''
                }
            }
        }

        stage('Generate Report') {
            steps {
                sh '.venv/bin/python generate_report.py'
            }
        }

        stage('Archive Artifacts') {
            steps {
                archiveArtifacts artifacts: 'reports/**', fingerprint: true, allowEmptyArchive: true
            }
        }

        stage('Send Report') {
            steps {
                sh 'curl -sS -f -X POST -H "Content-Type: application/json" --data @reports/test-report.json "$REPORT_URL"'
            }
        }
    }

    post {
        always {
            echo "Build finished with result: ${currentBuild.currentResult}"
        }
    }
}
