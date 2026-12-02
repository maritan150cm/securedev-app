pipeline {
    agent any

    stages {
        stage('Construccion') {
            steps {
                echo '=== Etapa 1: Construyendo imagen Docker de SecureDev ==='
                sh 'docker build -t securedev-app:latest .'
            }
        }
        stage('Revision SAST') {
            steps {
                echo '=== Etapa 2: Analisis Estatico de Seguridad (Bandit) ==='
                sh 'bandit -r app.py || true'
            }
        }
        stage('Pruebas y Despliegue') {
            steps {
                echo '=== Etapa 3: Pruebas de integridad y despliegue en contenedor ==='
                sh 'test -f app.py && test -f Dockerfile'
                sh 'docker rm -f securedev-app 2>/dev/null || true'
                sh 'docker run -d --name securedev-app --network devsecops-net -p 5000:5000 securedev-app:latest'
                sh 'sleep 4 && curl -s "http://securedev-app:5000/?input=SecureDev" | grep SecureDev'
            }
        }
        stage('Pruebas OWASP ZAP') {
            steps {
                echo '=== Etapa 4: Escaneo Dinamico Automatizado (OWASP ZAP) ==='
                sh 'mkdir -p zap-reports && chmod 777 zap-reports'
                sh '''
                docker run --rm --network devsecops-net \
                  -v $(pwd)/zap-reports:/zap/wrk/:rw \
                  ghcr.io/zaproxy/zaproxy:stable zap-baseline.py \
                  -t "http://securedev-app:5000/?input=test" \
                  -r zap_report.html || true
                '''
            }
        }
    }
    post {
        always {
            archiveArtifacts artifacts: 'zap-reports/zap_report.html', allowEmptyArchive: true
        }
    }
}
