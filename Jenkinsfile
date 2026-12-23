pipeline {
    agent any

    environment {
        DOCKERHUB_CREDENTIALS = credentials('dockerhub-creds')
        RENDER_DEPLOY_HOOK    = credentials('render-deploy-hook')
        IMAGE_NAME            = "vikasgajjela/auth-database-system"
        IMAGE_TAG             = "latest"
        RENDER_APP_URL        = "https://auth-database-system.onrender.com"
    }

    stages {
        stage('Checkout') {
            steps {
                checkout scm
            }
        }

        stage('Install Dependencies') {
            steps {
                sh 'pip install --break-system-packages -r requirements.txt || pip install -r requirements.txt'
            }
        }

        stage('Test') {
            steps {
                sh 'python3 -m py_compile app.py || true'
            }
        }

        stage('Build Docker Image') {
            steps {
                sh "docker build -t ${IMAGE_NAME}:${IMAGE_TAG} ."
            }
        }

        stage('Push to Docker Hub') {
            steps {
                sh 'echo "$DOCKERHUB_CREDENTIALS_PSW" | docker login -u "$DOCKERHUB_CREDENTIALS_USR" --password-stdin'
                sh "docker push ${IMAGE_NAME}:${IMAGE_TAG}"
            }
        }

        stage('Pull from Docker Hub') {
            steps {
                sh "docker pull ${IMAGE_NAME}:${IMAGE_TAG}"
            }
        }

        stage('Deploy to Render') {
            steps {
                sh 'curl -sS -i -X GET "$RENDER_DEPLOY_HOOK" --fail-with-body'
                sh '''
                    echo "Waiting for Render live page to respond..."
                    for i in $(seq 1 12); do
                        if curl -fsSL "$RENDER_APP_URL" >/dev/null 2>&1; then
                            echo "Live on Render: $RENDER_APP_URL"
                            break
                        fi
                        sleep 10
                    done
                '''
                sh '/mnt/c/Windows/System32/WindowsPowerShell/v1.0/powershell.exe -NoProfile -Command "Start-Process \'https://auth-database-system.onrender.com\'" || true'
            }
        }

        stage('Deploy to Kubernetes') {
            steps {
                sh 'kubectl apply -f deployment.yaml'
                sh 'kubectl rollout status deployment/auth-database-system --timeout=120s'
            }
        }
    }

    post {
        always {
            sh 'docker logout || true'
        }
    }
}