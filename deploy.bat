@echo off
REM Google Cloud Run Deployment Script for Windows
REM Make sure you have gcloud CLI installed and configured

setlocal enabledelayedexpansion

REM Configuration
set PROJECT_ID=%1
if "%PROJECT_ID%"=="" set PROJECT_ID=your-project-id
set REGION=%2
if "%REGION%"=="" set REGION=us-central1
set SERVICE_NAME=python-executor
set IMAGE_NAME=gcr.io/%PROJECT_ID%/%SERVICE_NAME%

echo 🚀 Deploying Python Code Execution Service to Google Cloud Run
echo Project ID: %PROJECT_ID%
echo Region: %REGION%
echo Service Name: %SERVICE_NAME%
echo Image: %IMAGE_NAME%
echo.

REM Check if gcloud is configured
gcloud auth list --filter=status:ACTIVE --format="value(account)" >nul 2>&1
if errorlevel 1 (
    echo ❌ Error: gcloud is not authenticated. Please run 'gcloud auth login' first.
    exit /b 1
)

REM Set the project
echo 📋 Setting project to %PROJECT_ID%...
gcloud config set project %PROJECT_ID%

REM Enable required APIs
echo 🔧 Enabling required APIs...
gcloud services enable cloudbuild.googleapis.com
gcloud services enable run.googleapis.com

REM Build and push the Docker image
echo 🏗️ Building and pushing Docker image...
gcloud builds submit --tag %IMAGE_NAME%

REM Deploy to Cloud Run
echo 🚀 Deploying to Cloud Run...
gcloud run deploy %SERVICE_NAME% ^
    --image %IMAGE_NAME% ^
    --platform managed ^
    --region %REGION% ^
    --allow-unauthenticated ^
    --port 8080 ^
    --memory 1Gi ^
    --cpu 1 ^
    --max-instances 10 ^
    --timeout 300 ^
    --concurrency 80

REM Get the service URL
for /f "tokens=*" %%i in ('gcloud run services describe %SERVICE_NAME% --region=%REGION% --format="value(status.url)"') do set SERVICE_URL=%%i

echo.
echo ✅ Deployment completed successfully!
echo 🌐 Service URL: %SERVICE_URL%
echo.
echo 🧪 Testing the service...

REM Test the service
echo Testing health endpoint...
curl -s "%SERVICE_URL%/health"

echo.
echo Testing script execution...
curl -s -X POST "%SERVICE_URL%/execute" ^
    -H "Content-Type: application/json" ^
    -d "{\"script\": \"def main(): return {'message': 'Hello from Cloud Run!', 'status': 'success'}\"}"

echo.
echo 🎉 Service is ready!
echo 📖 Documentation: https://github.com/your-repo/python-executor-service
echo 🔗 Service URL: %SERVICE_URL%

pause 