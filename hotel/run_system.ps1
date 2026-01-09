
Write-Host "Starting Royal Stay OS (Enterprise Edition)..." -ForegroundColor Cyan

# 1. Install Dependencies
Write-Host "Installing dependencies..." -ForegroundColor Yellow
pip install -r common/requirements.txt

# 2. Start Dashboard Only (Since user asked for specific Dashboard features first)
# For full system, we can uncomment others later.
$services = @(
    @{ Name="Dashboard"; Path="services/dashboard/app.py"; Port=5000 }
)

foreach ($svc in $services) {
    Write-Host "Starting $($svc.Name) on port $($svc.Port)..." -ForegroundColor Green
    Start-Process python -ArgumentList "$($svc.Path)" -WindowStyle Minimized
}

Write-Host "---------------------------------------------------"
Write-Host "SYSTEM ONLINE" -ForegroundColor Cyan
Write-Host "URL: http://localhost:5000"
Write-Host "Credentials:"
Write-Host "  Admin: admin / (Email code will print here)"
Write-Host "  Guest: guest / (Email code will print here)"
Write-Host "---------------------------------------------------"
