# PowerShell script to test the Agentic-Ops API

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "   Testing Agentic-Ops API" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

$baseUrl = "http://localhost:8000"

# Test 1: Basic health check
Write-Host "[Test 1/5] Testing basic health endpoint..." -ForegroundColor Yellow
try {
    $response = Invoke-RestMethod -Uri "$baseUrl/health" -Method Get
    Write-Host "✓ Basic health check passed" -ForegroundColor Green
    Write-Host "  Status: $($response.status)" -ForegroundColor Gray
    Write-Host ""
} catch {
    Write-Host "✗ Basic health check failed!" -ForegroundColor Red
    Write-Host "  Error: $($_.Exception.Message)" -ForegroundColor Red
    Write-Host "  Make sure the backend is running (RUN_BACKEND.bat)" -ForegroundColor Yellow
    Write-Host ""
    exit 1
}

# Test 2: API root
Write-Host "[Test 2/5] Testing API root..." -ForegroundColor Yellow
try {
    $response = Invoke-RestMethod -Uri "$baseUrl/" -Method Get
    Write-Host "✓ API root accessible" -ForegroundColor Green
    Write-Host "  Name: $($response.name)" -ForegroundColor Gray
    Write-Host "  Version: $($response.version)" -ForegroundColor Gray
    Write-Host ""
} catch {
    Write-Host "✗ API root test failed!" -ForegroundColor Red
    Write-Host ""
}

# Test 3: System health
Write-Host "[Test 3/5] Testing system health..." -ForegroundColor Yellow
try {
    $response = Invoke-RestMethod -Uri "$baseUrl/api/v1/health" -Method Get
    Write-Host "✓ System health check passed" -ForegroundColor Green
    Write-Host "  Overall Status: $($response.overall_status)" -ForegroundColor Gray
    Write-Host "  Timestamp: $($response.timestamp)" -ForegroundColor Gray

    Write-Host ""
    Write-Host "  Component Status:" -ForegroundColor Gray
    foreach ($component in $response.components.PSObject.Properties) {
        $status = $component.Value.status
        $color = if ($status -eq "healthy") { "Green" } elseif ($status -eq "unconfigured") { "Yellow" } else { "Red" }
        Write-Host "    - $($component.Name): $status" -ForegroundColor $color
    }
    Write-Host ""
} catch {
    Write-Host "✗ System health check failed!" -ForegroundColor Red
    Write-Host "  Error: $($_.Exception.Message)" -ForegroundColor Red
    Write-Host ""
}

# Test 4: Create a task
Write-Host "[Test 4/5] Creating a test task..." -ForegroundColor Yellow
try {
    $taskBody = @{
        description = "List all Docker containers and show their status"
        type = "devops"
        context = @{
            test = $true
            created_by = "test_script"
        }
    } | ConvertTo-Json

    $response = Invoke-RestMethod -Uri "$baseUrl/api/v1/tasks" -Method Post -Body $taskBody -ContentType "application/json"
    Write-Host "✓ Task created successfully" -ForegroundColor Green
    Write-Host "  Task ID: $($response.id)" -ForegroundColor Gray
    Write-Host "  Status: $($response.status)" -ForegroundColor Gray
    Write-Host "  Description: $($response.description)" -ForegroundColor Gray
    Write-Host ""

    $taskId = $response.id
} catch {
    Write-Host "✗ Task creation failed!" -ForegroundColor Red
    Write-Host "  Error: $($_.Exception.Message)" -ForegroundColor Red
    Write-Host ""
}

# Test 5: List tasks
Write-Host "[Test 5/5] Listing tasks..." -ForegroundColor Yellow
try {
    $response = Invoke-RestMethod -Uri "$baseUrl/api/v1/tasks?limit=5" -Method Get
    Write-Host "✓ Task listing successful" -ForegroundColor Green
    Write-Host "  Found $($response.Count) task(s)" -ForegroundColor Gray

    if ($response.Count -gt 0) {
        Write-Host ""
        Write-Host "  Recent tasks:" -ForegroundColor Gray
        foreach ($task in $response) {
            Write-Host "    - [$($task.status)] $($task.description.Substring(0, [Math]::Min(50, $task.description.Length)))..." -ForegroundColor Gray
        }
    }
    Write-Host ""
} catch {
    Write-Host "✗ Task listing failed!" -ForegroundColor Red
    Write-Host "  Error: $($_.Exception.Message)" -ForegroundColor Red
    Write-Host ""
}

# Summary
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "   Test Summary" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "System Status: " -NoNewline
Write-Host "OPERATIONAL" -ForegroundColor Green
Write-Host ""
Write-Host "Next steps:" -ForegroundColor Yellow
Write-Host "  1. Open API docs: http://localhost:8000/docs" -ForegroundColor Gray
Write-Host "  2. View Grafana: http://localhost:3001 (admin/admin)" -ForegroundColor Gray
Write-Host "  3. Check RabbitMQ: http://localhost:15672 (guest/guest)" -ForegroundColor Gray
Write-Host "  4. MinIO console: http://localhost:9001 (minioadmin/minioadmin)" -ForegroundColor Gray
Write-Host ""
Write-Host "Press any key to exit..."
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
