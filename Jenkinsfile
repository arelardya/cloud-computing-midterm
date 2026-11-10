pipeline {
    agent { label 'facility-docker' }
    options {
        skipDefaultCheckout(true)
        disableConcurrentBuilds()
        timeout(time: 15, unit: 'MINUTES')
        timestamps()
    }
    triggers { githubPush() }
    environment {
        PYTHONUNBUFFERED = '1'
        COMPOSE_PROJECT_NAME = 'cloud-midterm'
        APP_PORT = '18080'
    }
    stages {
        stage('Checkout') {
            steps {
                checkout scm
                sh 'test "$(git rev-parse HEAD)" = "$(git rev-parse origin/main)"'
            }
        }
        stage('Syntax Check') {
            steps {
                sh '''
                    set -eu
                    test -f app.py
                    test -f Dockerfile
                    test -f docker-compose.yml
                    test -f frontend/index.html
                    command -v python3
                    command -v node
                    docker compose version
                    docker info >/dev/null
                    python3 -m py_compile app.py scripts/*.py
                    python3 scripts/check_frontend.py
                    python3 -m unittest discover -s tests -v
                    docker compose config -q
                '''
            }
        }
        stage('Build Image') {
            steps { sh 'docker compose build --pull' }
        }
        stage('Automated Deployment') {
            steps {
                sh 'docker compose up -d --wait --wait-timeout 90'
            }
        }
        stage('Health Check') {
            steps {
                sh 'python3 scripts/health_check.py "${APP_HEALTH_URL:-http://127.0.0.1:${APP_PORT}}"'
                sh 'docker compose ps'
            }
        }
    }
    post {
        failure {
            sh 'docker compose ps || true'
            sh 'docker compose logs --tail=80 || true'
        }
        success {
            echo 'Facility reporting: build, deployment, and frontend/API health check passed.'
        }
    }
}
