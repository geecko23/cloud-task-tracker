
pipeline {
    agent any

    environment {
        AWS_REGION = 'us-east-1'
        S3_BUCKET = 'cloud-task-tracker-deploy'
        EC2_HOST = '98.91.25.222'
        EC2_USER = 'ubuntu'
    }

    stages {

        stage('Checkout Confirmation') {
            steps {
                echo '==== Verifying Workspace ===='
                pwd()

                echo '==== Checking Required Files ===='
                sh '''
                    test -f app.py
                    test -f requirements.txt
                    echo "All required files exist"
                '''
            }
        }

        stage('Test') {
            steps {
                sh '''
                    if [ ! -d .venv ]; then
                        python3 -m venv .venv
                    fi

                    . .venv/bin/activate

                    python -m pip install --upgrade pip
                    python -m pip install -r requirements-dev.txt

                    python -m pytest tests/
                '''
            }
        }

        stage('Build') {
            steps {
                sh '''
                    zip deployment-${BUILD_NUMBER}.zip \
                        app.py requirements.txt requirements-dev.txt
                '''
            }
        }

        stage('Upload to S3') {
            steps {
                sh '''
                    aws s3 cp deployment-${BUILD_NUMBER}.zip \
                        s3://${S3_BUCKET}/jenkins-deployments/deployment-${BUILD_NUMBER}.zip \
                        --region ${AWS_REGION}
                '''
            }
        }

        // stage('Deploy') {
        //     steps {
        //         sshagent(credentials: ['ec2-deploy-key']) {
        //             sh '''
        //                 scp -o StrictHostKeyChecking=yes \
        //                     deploy/deploy.sh \
        //                     ${EC2_USER}@${EC2_HOST}:/tmp/deploy.sh

        //                 ssh -o StrictHostKeyChecking=yes \
        //                     ${EC2_USER}@${EC2_HOST} \
        //                     "bash /tmp/deploy.sh ${BUILD_NUMBER}"
        //             '''
        //         }
        //     }
        // }
        stage('Deploy') {
            steps {
                sh '''
                    scp -i /var/lib/jenkins/.ssh/cloud-task-tracker \
                        -o StrictHostKeyChecking=yes \
                        deploy/deploy.sh \
                        ${EC2_USER}@${EC2_HOST}:/tmp/deploy.sh

                    ssh -i /var/lib/jenkins/.ssh/cloud-task-tracker \
                        -o StrictHostKeyChecking=yes \
                        ${EC2_USER}@${EC2_HOST} \
                        "bash /tmp/deploy.sh ${BUILD_NUMBER}"
                '''
            }
        }
        stage('Health Check') {
            steps {
                sh '''
                    curl --fail --retry 5 --retry-delay 5 \
                        http://${EC2_HOST}/health
                '''
            }
        }
    }
}
