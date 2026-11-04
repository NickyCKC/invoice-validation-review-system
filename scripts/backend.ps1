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
function Invoke-Maven([string[]]$MavenArguments) {
    # Windows PowerShell can turn redirected native stderr into terminating errors.
    # A native command's exit code, not the presence of warning text, determines success.
    $ErrorActionPreference = 'Continue'
    & $maven -B -C -ntp -f "$projectRoot\backend\pom.xml" @MavenArguments
    if ($LASTEXITCODE -ne 0) { throw "Maven failed with exit code $LASTEXITCODE" }
}
try {
    switch ($Task) {
        'run' { Invoke-Maven -MavenArguments @('spring-boot:run') }
        'test' { Invoke-Maven -MavenArguments @('verify') }
        'package' { Invoke-Maven -MavenArguments @('-DskipTests', 'package') }
        'versions' { Invoke-Maven -MavenArguments @('dependency:tree') }
    }
    if ($LASTEXITCODE -ne 0) { throw "Maven failed with exit code $LASTEXITCODE" }
} finally {
    Remove-Item Env:DATABASE_PASSWORD,Env:TEST_DATABASE_PASSWORD -ErrorAction SilentlyContinue
    $env:DEBUG = $originalDebug
}
