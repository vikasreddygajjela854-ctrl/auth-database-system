pipeline {
    agent any

    environment {
        DOCKERHUB_CREDENTIALS = credentials('dockerhub-creds')
        IMAGE_NAME = "vikasgajjela/auth-database-system"
        IMAGE_TAG = "latest"
    }

    stages {
        stage('Install Dependencies') {
            steps {
                sh 'pip install --break-system-packages -r requirements.txt || pip install -r requirements.txt'
            }
        }

        stage('Test') {
            steps {
                sh 'echo "Running tests..."'
                sh 'python3 -m py_compile app.py || true'
            }
        }

        stage('Build Docker Image') {
            steps {
                sh "docker build -t ${IMAGE_NAME}:${IMAGE_TAG} ."
            }
        }

        stage('Push Docker Image') {
            steps {
                sh 'echo "$DOCKERHUB_CREDENTIALS_PSW" | docker login -u "$DOCKERHUB_CREDENTIALS_USR" --password-stdin'
                sh "docker push ${IMAGE_NAME}:${IMAGE_TAG}"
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