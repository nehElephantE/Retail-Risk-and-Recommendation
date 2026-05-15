# run.ps1 - One script to run everything

param(
    [switch]$local,
    [switch]$deploy,
    [switch]$full,
    [switch]$clean,
    [switch]$test
)

$GREEN = "Green"
$YELLOW = "Yellow"
$RED = "Red"
$CYAN = "Cyan"
$WHITE = "White"

function Write-Step {
    param([string]$Message)
    Write-Host "`n========================================" -ForegroundColor $CYAN
    Write-Host $Message -ForegroundColor $CYAN
    Write-Host "========================================" -ForegroundColor $CYAN
}

function Clean {
    Write-Step "CLEANING FILES"
    
    $dirsToRemove = @("bronze", "data", "logs", "__pycache__", "app\__pycache__", "tests\__pycache__")
    foreach ($dir in $dirsToRemove) {
        if (Test-Path $dir) {
            Remove-Item -Path $dir -Recurse -Force
            Write-Host "  Removed: $dir" -ForegroundColor $GREEN
        }
    }
    
    $filesToRemove = @("*.csv", "*.json", "azure_api_url.txt", "azure_urls.txt")
    foreach ($pattern in $filesToRemove) {
        Get-ChildItem -Path . -Filter $pattern -ErrorAction SilentlyContinue | ForEach-Object {
            Remove-Item $_.FullName -Force
            Write-Host "  Removed: $($_.Name)" -ForegroundColor $GREEN
        }
    }
    
    Write-Host "Clean complete!" -ForegroundColor $GREEN
}

function GenerateData {
    Write-Step "GENERATING SYNTHETIC DATA"
    
    New-Item -ItemType Directory -Path "bronze" -Force | Out-Null
    New-Item -ItemType Directory -Path "data" -Force | Out-Null
    
    python generate_sample_data.py
    
    if ($LASTEXITCODE -eq 0) {
        Write-Host "Data generated successfully!" -ForegroundColor $GREEN
    } else {
        Write-Host "Data generation failed!" -ForegroundColor $RED
        exit 1
    }
}

function UploadToAzure {
    Write-Step "UPLOADING TO AZURE STORAGE"
    
    python upload_to_adls.py
    
    if ($LASTEXITCODE -eq 0) {
        Write-Host "Upload complete!" -ForegroundColor $GREEN
    } else {
        Write-Host "Upload failed!" -ForegroundColor $RED
        exit 1
    }
}

function ShowDatabricksInstructions {
    Write-Step "DATABRICKS NOTEBOOKS - MANUAL STEP REQUIRED"
    
    Write-Host ""
    Write-Host "WARNING: Databricks transformations need to be run manually!" -ForegroundColor $RED
    Write-Host ""
    Write-Host "The following notebooks MUST be run in order on Azure Databricks:" -ForegroundColor $YELLOW
    Write-Host ""
    Write-Host "NOTEBOOK 1: Bronze to Silver Transformation" -ForegroundColor $CYAN
    Write-Host "  Path: /Users/your-email/01_bronze_to_silver_transformation" -ForegroundColor $WHITE
    Write-Host "  What it does: Cleans raw JSON, removes duplicates, fixes types" -ForegroundColor $WHITE
    Write-Host ""
    Write-Host "NOTEBOOK 2: Silver to Gold (Feature Engineering)" -ForegroundColor $CYAN
    Write-Host "  Path: /Users/your-email/02_feature_engineering_gold" -ForegroundColor $WHITE
    Write-Host "  What it does: Creates customer features, product features" -ForegroundColor $WHITE
    Write-Host ""
    Write-Host "NOTEBOOK 3: Credit Risk Model Training" -ForegroundColor $CYAN
    Write-Host "  Path: /Users/your-email/03_credit_risk_model" -ForegroundColor $WHITE
    Write-Host "  What it does: Trains Random Forest model, logs to MLflow" -ForegroundColor $WHITE
    Write-Host ""
    Write-Host "NOTEBOOK 4: Recommendation Engine (ALS)" -ForegroundColor $CYAN
    Write-Host "  Path: /Users/your-email/04_recommendation_engine" -ForegroundColor $WHITE
    Write-Host "  What it does: Trains ALS model, generates recommendations" -ForegroundColor $WHITE
    Write-Host ""
    Write-Host "STEPS TO EXECUTE:" -ForegroundColor $YELLOW
    Write-Host "  1. Open your Databricks workspace in browser" -ForegroundColor $WHITE
    Write-Host "  2. Navigate to Workspace -> Users -> your-email" -ForegroundColor $WHITE
    Write-Host "  3. Open each notebook in order (1, 2, 3, 4)" -ForegroundColor $WHITE
    Write-Host "  4. Attach your cluster to each notebook" -ForegroundColor $WHITE
    Write-Host "  5. Click 'Run All' for each notebook" -ForegroundColor $WHITE
    Write-Host "  6. Wait for completion before running the next" -ForegroundColor $WHITE
    Write-Host ""
    Write-Host "AFTER completing all notebooks, run: .\run.ps1 -local" -ForegroundColor $GREEN
    Write-Host ""
}

function StartLocal {
    Write-Step "STARTING LOCAL SERVICES"
    
    Write-Host "NOTE: This starts the API and UI with existing data." -ForegroundColor $YELLOW
    Write-Host "If you haven't run Databricks notebooks yet, the models won't be trained." -ForegroundColor $YELLOW
    Write-Host ""
    
    $ports = @(8000, 8501)
    foreach ($port in $ports) {
        $process = netstat -ano | findstr ":$port" | findstr "LISTENING"
        if ($process) {
            $pid = ($process -split '\s+')[-1]
            Stop-Process -Id $pid -Force -ErrorAction SilentlyContinue
            Write-Host "Stopped process on port $port" -ForegroundColor $YELLOW
        }
    }
    
    Write-Host "Starting API on port 8000..." -ForegroundColor $YELLOW
    Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$PWD'; python app/main.py"
    Start-Sleep -Seconds 3
    
    Write-Host "Starting UI on port 8501..." -ForegroundColor $YELLOW
    Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$PWD'; streamlit run app/ui.py --server.port=8501"
    Start-Sleep -Seconds 5
    
    Write-Host "Local services started!" -ForegroundColor $GREEN
    Write-Host "ACCESS:" -ForegroundColor $CYAN
    Write-Host "  API: http://localhost:8000" -ForegroundColor $YELLOW
    Write-Host "  UI: http://localhost:8501" -ForegroundColor $YELLOW
    Write-Host "  API Docs: http://localhost:8000/docs" -ForegroundColor $YELLOW
}

function TestAPI {
    Write-Step "TESTING API ENDPOINTS"
    
    Start-Sleep -Seconds 2
    python tests/test_simple.py
    
    if ($LASTEXITCODE -eq 0) {
        Write-Host "All tests passed!" -ForegroundColor $GREEN
    } else {
        Write-Host "Some tests failed!" -ForegroundColor $RED
    }
}

function ShowHelp {
    Write-Host ""
    Write-Host "========================================" -ForegroundColor $CYAN
    Write-Host "Retail Risk & Recommendation System" -ForegroundColor $CYAN
    Write-Host "========================================" -ForegroundColor $CYAN
    Write-Host ""
    Write-Host "USAGE:" -ForegroundColor $YELLOW
    Write-Host "  .\run.ps1 -full               Generate data, upload to Azure, show Databricks instructions"
    Write-Host "  .\run.ps1 -local              Start API + UI locally (after Databricks)"
    Write-Host "  .\run.ps1 -test               Test API endpoints"
    Write-Host "  .\run.ps1 -clean              Clean all generated files"
    Write-Host ""
    Write-Host "COMPLETE WORKFLOW:" -ForegroundColor $GREEN
    Write-Host "  1. .\run.ps1 -full            # Generates data, uploads to Azure"
    Write-Host "  2. Run Databricks notebooks manually (see instructions)"
    Write-Host "  3. .\run.ps1 -local           # Start API and UI"
    Write-Host "  4. .\run.ps1 -test            # Verify endpoints"
    Write-Host ""
}

# Main execution
if (-not ($local -or $deploy -or $full -or $clean -or $test)) {
    ShowHelp
    exit 0
}

if ($clean) { Clean }

if ($full) { 
    Clean
    GenerateData
    UploadToAzure
    ShowDatabricksInstructions
}

if ($local) { 
    if (-not (Test-Path "bronze/transactions.json")) {
        Write-Host "No data found. Run: .\run.ps1 -full first" -ForegroundColor $RED
        exit 1
    }
    StartLocal 
}

if ($test) { TestAPI }

if ($deploy) {
    Write-Step "DEPLOYING TO AZURE"
    Write-Host "This function requires additional setup." -ForegroundColor $YELLOW
    Write-Host "Run the deployment manually using Docker and Azure CLI" -ForegroundColor $WHITE
}

Write-Host "Done!" -ForegroundColor $GREEN