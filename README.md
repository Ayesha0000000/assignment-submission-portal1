# Assignment Submission Portal - Jenkins CI (CSC418 Assignment 3)

Student: Ayesha | Reg. No: FA23-BSE-032 | COMSATS University Islamabad, Attock Campus

A simple Assignment Submission Portal with automated tests. Every push to GitHub is tested automatically by a Jenkins pipeline running on a Docker-based Jenkins Agent.

## Project Structure

- app/ - Portal source code
- tests/ - Automated pytest test cases
- receiver.py - Local Flask report receiver
- generate_report.py - Generates test reports
- Dockerfile.agent - Jenkins Agent image
- Jenkinsfile - Pipeline definition
- requirements.txt - Python dependencies
- run.py - Starts the portal

## Requirements

- Windows 11 with Docker Desktop (WSL 2 backend), or Linux with Docker Engine
- Python 3.10+
- Git

## 1. Run Application and Tests

    python -m venv .venv
    .venv\Scripts\activate
    pip install -r requirements.txt pytest
    python run.py
    python -m pytest -v

## 2. Start Local Report Receiver

    python receiver.py

Receiver runs on http://localhost:5001/report.
Start it before running the Jenkins pipeline.

## 3. Create Docker Resources

    docker network create fa23-bse-032-jenkins-network
    docker volume create fa23-bse-032-jenkins-home
    docker volume create fa23-bse-032-agent-workspace

## 4. Configure Jenkins

Create the Jenkins Controller and Agent using Docker.
Set Controller executors to 0 and Agent label to:

    fa23-bse-032-linux

## 5. Create Pipeline Job

- Job name: fa23-bse-032-assignment-pipeline
- Type: Pipeline
- Definition: Pipeline script from SCM
- SCM: Git
- Repository: https://github.com/Ayesha0000000/assignment-submission-portal1.git
- Branch: */main
- Script Path: Jenkinsfile
- Poll SCM: H/2 * * * *

## 6. Pipeline Stages

1. Checkout
2. Environment Check
3. Install Dependencies
4. Test
5. Generate Report
6. Archive Artifacts
7. Send Report

## Useful Commands

    docker ps
    docker stats --no-stream
    docker stop fa23-bse-032-jenkins-agent
    docker start fa23-bse-032-jenkins-agent