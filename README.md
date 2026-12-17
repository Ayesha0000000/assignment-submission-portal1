# Assignment Submission Portal - Jenkins CI (CSC418 Assignment 3)

Student: Ayesha | Reg. No: FA23-BSE-032 | COMSATS University Islamabad, Attock Campus

A simple Assignment Submission Portal with automated tests. Every push to GitHub is
tested automatically by a Jenkins pipeline that runs on a Docker-based Jenkins Agent.

## Project structure

    app/                Portal source code (validation + saving submissions)
    tests/              Automated pytest test cases
    receiver.py         Local Flask report receiver (port 5001)
    generate_report.py  Builds reports/test-report.json from real test results
    Dockerfile.agent    Jenkins Agent image (Python, Git, curl)
    Jenkinsfile         Pipeline definition
    requirements.txt    Python dependencies
    run.py              Starts the portal on http://127.0.0.1:5000

## Requirements

- Windows 11 with Docker Desktop (WSL 2 backend), or Linux with Docker Engine
- Python 3.10+ and Git

## 1. Run the application and tests locally

    python -m venv .venv
    .venv\Scripts\activate
    pip install -r requirements.txt pytest
    python run.py              # portal at http://127.0.0.1:5000
    python -m pytest -v        # automated tests

## 2. Start the local report receiver (outside Docker)

    python receiver.py

It listens on 0.0.0.0:5001 and accepts reports at http://localhost:5001/report.
Start it BEFORE running the pipeline.

## 3. Create the Docker resources

    docker network create fa23-bse-032-jenkins-network
    docker volume create fa23-bse-032-jenkins-home
    docker volume create fa23-bse-032-agent-workspace
    docker run -d --name fa23-bse-032-jenkins-controller `
      --network fa23-bse-032-jenkins-network --cpus 1.5 --memory 2g `
      -p 8080:8080 -v fa23-bse-032-jenkins-home:/var/jenkins_home `
      jenkins/jenkins:lts-jdk17

Open http://localhost:8080, unlock Jenkins with the initial admin password, install the
suggested plugins and create the admin user.

## 4. Configure the Controller and the Agent

1. Manage Jenkins > Nodes > Built-In Node > Configure: set Number of executors to 0.
2. Manage Jenkins > Nodes > New Node: name fa23-bse-032-linux, type Permanent Agent,
   remote root directory /home/jenkins/agent, label fa23-bse-032-linux,
   launch method "Launch agent by connecting it to the controller" with WebSocket enabled.
3. Copy the secret shown on the node page, then build and start the Agent:

        docker build -f Dockerfile.agent -t fa23-bse-032-agent-image .
        docker run -d --name fa23-bse-032-jenkins-agent `
          --network fa23-bse-032-jenkins-network --cpus 1 --memory 1g `
          -v fa23-bse-032-agent-workspace:/home/jenkins/agent `
          -e JENKINS_URL=http://fa23-bse-032-jenkins-controller:8080 `
          -e JENKINS_AGENT_NAME=fa23-bse-032-linux `
          -e JENKINS_SECRET=<paste-secret-here> `
          -e JENKINS_AGENT_WORKDIR=/home/jenkins/agent `
          -e JENKINS_WEB_SOCKET=true `
          --add-host host.docker.internal:host-gateway `
          fa23-bse-032-agent-image

## 5. Create the pipeline job

New Item > Pipeline > name fa23-bse-032-assignment-pipeline > Pipeline script from SCM >
Git > repository URL of this repo > branch */main > Script Path: Jenkinsfile.
Under Build Triggers, tick Poll SCM with the schedule `H/2 * * * *`.

## 6. Run

Push a commit (or click Build Now). Jenkins runs the stages Checkout, Environment Check,
Install Dependencies, Test, Generate Report, Archive Artifacts and Send Report.
The JSON report is archived in Jenkins and received by the local receiver.

## Useful commands

    docker ps
    docker stats --no-stream
    docker stop fa23-bse-032-jenkins-agent
    docker start fa23-bse-032-jenkins-agent
