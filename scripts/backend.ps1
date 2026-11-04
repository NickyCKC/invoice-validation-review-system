param([ValidateSet('run','test','package','versions')][string]$Task = 'run')
$ErrorActionPreference = 'Stop'
$projectRoot = Split-Path $PSScriptRoot -Parent
$env:JAVA_HOME = Join-Path $projectRoot '.local\tools\jdk-21.0.13+9'
$maven = Join-Path $projectRoot '.local\tools\apache-maven-3.9.11\bin\mvn.cmd'
if (!(Test-Path -LiteralPath $maven) -or !(Test-Path -LiteralPath "$env:JAVA_HOME\bin\java.exe")) {
    throw 'Run .\scripts\setup-tools.ps1 first.'
}
$settingsPath = Join-Path $projectRoot '.local\database.json'
if (!(Test-Path -LiteralPath $settingsPath)) { throw 'Start npm run db first.' }
$settings = Get-Content -LiteralPath $settingsPath -Raw | ConvertFrom-Json
if ($settings.port -ne 55435 -or $settings.user -ne 'invoice_admin') { throw 'Unexpected database configuration.' }
$env:DATABASE_URL = 'jdbc:postgresql://127.0.0.1:55435/invoice_review'
$env:DATABASE_USER = 'invoice_app'
$env:DATABASE_PASSWORD = $settings.appPassword
$env:TEST_DATABASE_URL = 'jdbc:postgresql://127.0.0.1:55435/invoice_review_test'
$env:TEST_DATABASE_USER = 'invoice_test'
$env:TEST_DATABASE_PASSWORD = $settings.testPassword
$env:MAVEN_OPTS = '-Xmx768m'
$originalDebug = $env:DEBUG
$env:DEBUG = 'false'
try {
    switch ($Task) {
        'run' { & $maven -B -C -ntp -f "$projectRoot\backend\pom.xml" spring-boot:run }
        'test' { & $maven -B -C -ntp -f "$projectRoot\backend\pom.xml" verify }
        'package' { & $maven -B -C -ntp -f "$projectRoot\backend\pom.xml" -DskipTests package }
        'versions' { & $maven -B -C -ntp -f "$projectRoot\backend\pom.xml" dependency:tree }
    }
    if ($LASTEXITCODE -ne 0) { throw "Maven failed with exit code $LASTEXITCODE" }
} finally {
    Remove-Item Env:DATABASE_PASSWORD,Env:TEST_DATABASE_PASSWORD -ErrorAction SilentlyContinue
    $env:DEBUG = $originalDebug
}
