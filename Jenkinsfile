pipeline {
    agent any
    environment {
        PYTHONUNBUFFERED = '1'
        PROJECT_NAME = 'facility-reports-app'
        BACKEND_IMAGE = 'facility-reports-backend'
        BACKEND_CONTAINER = 'facility-backend-container'
        NETWORK_NAME = 'app-net'
        VOLUME_NAME = 'facility-data'
        BACKEND_PORT = '5000'
    }
    stages {
        stage('1. Checkout') {
            steps {
                echo '1. Mengambil source code terbaru dari GitHub...'
                checkout scm
            }
        }
        stage('2. Syntax Check') {
            steps {
                echo '2. Memeriksa sintaks kode Python (app.py)...'
                sh '''
                if [ -f "app.py" ]; then
                    python3 -m py_compile app.py
                elif [ -f "backend/app.py" ]; then
                    python3 -m py_compile backend/app.py
                else
                    echo "Info: app.py belum tersedia di repo."
                fi
                '''
            }
        }
        stage('3. Build Image') {
            steps {
                echo '3. Membangun Docker Image...'
                sh '''
                if [ -f "docker-compose.yml" ] || [ -f "docker-compose.yaml" ]; then
                    docker compose build || docker-compose build
                elif [ -f "Dockerfile" ]; then
                    docker build -t ${BACKEND_IMAGE}:${BUILD_NUMBER} .
                    docker tag ${BACKEND_IMAGE}:${BUILD_NUMBER} ${BACKEND_IMAGE}:latest
                elif [ -f "backend/Dockerfile" ]; then
                    docker build -t ${BACKEND_IMAGE}:${BUILD_NUMBER} ./backend
                    docker tag ${BACKEND_IMAGE}:${BUILD_NUMBER} ${BACKEND_IMAGE}:latest
                else
                    echo "Info: Dockerfile / docker-compose.yml belum tersedia (menunggu bagian Docker)."
                fi
                '''
            }
        }
        stage('4. Automated Deployment') {
            steps {
                echo '4. Menjalankan Automated Deployment dengan Volume & Custom Network...'
                sh '''
                docker network create ${NETWORK_NAME} 2>/dev/null || true
                docker volume create ${VOLUME_NAME} 2>/dev/null || true

                if [ -f "docker-compose.yml" ] || [ -f "docker-compose.yaml" ]; then
                    docker compose up -d --build || docker-compose up -d --build
                elif [ -f "Dockerfile" ] || [ -f "backend/Dockerfile" ]; then
                    docker stop ${BACKEND_CONTAINER} 2>/dev/null || true
                    docker rm ${BACKEND_CONTAINER} 2>/dev/null || true
                    docker run -d \
                      --name ${BACKEND_CONTAINER} \
                      --network ${NETWORK_NAME} \
                      -p ${BACKEND_PORT}:5000 \
                      -v ${VOLUME_NAME}:/var/lib/backend_data \
                      ${BACKEND_IMAGE}:latest
                else
                    echo "Info: Deployment menunggu file Dockerfile / docker-compose.yml dari anggota 3."
                fi
                '''
            }
        }
        stage('5. Health Check') {
            steps {
                echo '5. Memeriksa status layanan Backend API (/tasks & /health)...'
                sh '''
                sleep 3
                if [ -f "docker-compose.yml" ] || [ -f "Dockerfile" ] || [ -f "backend/Dockerfile" ]; then
                    curl -fsS http://localhost:${BACKEND_PORT}/reports || curl -fsS http://localhost:${BACKEND_PORT}/tasks || curl -fsS http://localhost:${BACKEND_PORT}/health
                    docker ps
                else
                    echo "Info: Health check siap dijalankan setelah Dockerfile / docker-compose.yml tersedia."
                fi
                '''
            }
        }
    }
    post {
        success {
            echo 'CI/CD Pipeline Studi Kasus 8 (Laporan Kerusakan Fasilitas Kampus) berhasil dijalankan!'
        }
        failure {
            echo 'CI/CD Pipeline mengalami kegagalan. Periksa Console Output.'
        }
    }
}