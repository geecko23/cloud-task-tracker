
pipeline {
    agent any

    environment {
        AWS_REGION = 'us-east-1'
        S3_BUCKET = 'cloud-task-tracker-deploy'
        EC2_INSTANCE_ID = 'i-0f01bbb728ae1ec5d'
        EC2_USER = 'ubuntu'
    }

    stages {

        stage('Get EC2 IP') {
            steps {
                script {
                    env.EC2_IP = sh(
                        script: '''
                            aws ec2 describe-instances \
                                --instance-ids ${EC2_INSTANCE_ID} \
                                --query 'Reservations[0].Instances[0].PublicIpAddress' \
                                --output text \
                                --region ${AWS_REGION}
                        ''',
                        returnStdout: true
                    ).trim()

                    if (!env.EC2_IP || env.EC2_IP == 'None') {
                        error('Could not retrieve EC2 public IP')
                    }

                    echo "EC2 IP: ${env.EC2_IP}"
                }
            }
        }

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
                        app.py requirements.txt
                '''
            }
        }

        stage('Upload to S3') {
            steps {
                sh '''
                    aws s3 cp deployment-${BUILD_NUMBER}.zip \
                        s3://${S3_BUCKET}/jenkins-deployments/deployment-${BUILD_NUMBER}.zip \
                        --region ${AWS_REGION}

                    rm deployment-${BUILD_NUMBER}.zip
                '''
            }
        }

        stage('Deploy') {
            steps {
                sh '''
                    ssh -i /var/lib/jenkins/.ssh/cloud-task-tracker \
                        -o StrictHostKeyChecking=yes \
                        ${EC2_USER}@${EC2_IP} \
                        "sudo bash /opt/cloud/deploy.sh deployment-${BUILD_NUMBER}.zip"
                '''
            }
        }

        stage('Health Check') {
            steps {
                sh '''
                    curl --fail --retry 5 --retry-delay 5 \
                        http://${EC2_IP}/health
                '''
            }
        }
    }
}
