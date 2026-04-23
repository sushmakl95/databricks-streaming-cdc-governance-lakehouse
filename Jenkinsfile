pipeline {
    agent { docker { image 'eclipse-temurin:17-jdk-jammy' } }

    options {
        timeout(time: 20, unit: 'MINUTES')
        timestamps()
    }

    stages {
        stage('Setup') {
            steps {
                sh 'apt-get update && apt-get install -y python3 python3-pip python3-venv'
                sh 'pip3 install -r requirements-dev.txt'
            }
        }
        stage('Lint') {
            steps {
                sh 'ruff check .'
                sh 'black --check .'
                sh 'yamllint .'
            }
        }
        stage('Tests') {
            steps {
                sh 'pytest tests/unit -v --junitxml=reports/junit.xml'
            }
            post {
                always { junit 'reports/junit.xml' }
            }
        }
    }
}
