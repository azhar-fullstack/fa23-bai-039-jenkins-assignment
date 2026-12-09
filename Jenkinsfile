// CSC418 Assignment 3 - Jenkins Pipeline Automation
// Student: Azhar Mehmood (FA23-BAI-039)
// Runs ONLY on the Jenkins agent labelled fa23-bai-039-linux (the controller has 0 executors).

pipeline {
    agent { label 'fa23-bai-039-linux' }

    // Automatic triggering: Jenkins polls GitHub about every 2 minutes for new commits.
    triggers {
        pollSCM('H/2 * * * *')
    }

    options {
        timestamps()
        buildDiscarder(logRotator(numToKeepStr: '50'))
        disableConcurrentBuilds()
    }

    environment {
        REPORT_URL  = 'http://host.docker.internal:5001/report'
        REPORTS_DIR = 'reports'
        PIP_DISABLE_PIP_VERSION_CHECK = '1'
    }

    stages {
        stage('Checkout') {
            steps {
                // Check out the exact revision that triggered this build
                checkout scm
                sh 'git log -1 --pretty="Commit: %H%nAuthor: %an%nMessage: %s"'
            }
        }

        stage('Environment Check') {
            steps {
                echo "Job name     : ${env.JOB_NAME}"
                echo "Build number : ${env.BUILD_NUMBER}"
                echo "Agent name   : ${env.NODE_NAME}"
                sh '''
                    rm -rf "$REPORTS_DIR" && mkdir -p "$REPORTS_DIR"
                    {
                      echo "job_name=$JOB_NAME"
                      echo "build_number=$BUILD_NUMBER"
                      echo "agent_name=$NODE_NAME"
                      echo "agent_hostname=$(hostname)"
                      echo "workspace=$WORKSPACE"
                      echo "git_commit=$GIT_COMMIT"
                      echo "python=$(python3 --version 2>&1)"
                    } | tee "$REPORTS_DIR/build-info.txt"
                '''
            }
        }

        stage('Install Dependencies') {
            steps {
                sh '''
                    python3 -m venv .venv
                    . .venv/bin/activate
                    pip install -r requirements.txt
                '''
            }
        }

        stage('Test') {
            steps {
                // catchError: a failing test marks the build FAILED,
                // but the later stages (report, archive, send) still run.
                catchError(buildResult: 'FAILURE', stageResult: 'FAILURE') {
                    sh '''
                        . .venv/bin/activate
                        rc=0
                        python -m pytest --junitxml="$REPORTS_DIR/junit.xml" > "$REPORTS_DIR/pytest-output.txt" 2>&1 || rc=$?
                        cat "$REPORTS_DIR/pytest-output.txt"
                        exit $rc
                    '''
                }
            }
            post {
                always {
                    junit allowEmptyResults: true, testResults: 'reports/junit.xml'
                }
            }
        }

        stage('Generate Report') {
            steps {
                catchError(buildResult: 'FAILURE', stageResult: 'FAILURE') {
                    sh 'python3 scripts/generate_report.py "$REPORTS_DIR/junit.xml" "$REPORTS_DIR/test-report.json"'
                }
            }
        }

        stage('Archive Artifacts') {
            steps {
                archiveArtifacts artifacts: 'reports/**', allowEmptyArchive: true, fingerprint: true
            }
        }

        stage('Send Report') {
            steps {
                catchError(buildResult: 'FAILURE', stageResult: 'FAILURE') {
                    sh 'python3 scripts/send_report.py "$REPORTS_DIR/test-report.json" "$REPORT_URL"'
                }
            }
        }
    }

    post {
        always {
            echo "Pipeline finished: ${currentBuild.currentResult} (agent ${env.NODE_NAME})"
        }
    }
}
