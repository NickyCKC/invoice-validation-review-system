$ErrorActionPreference = 'Stop'
$projectRoot = Split-Path $PSScriptRoot -Parent
$toolsDir = Join-Path $projectRoot '.local\tools'
New-Item -ItemType Directory -Force -Path $toolsDir | Out-Null

function Get-VerifiedArchive($Url, $Destination, $Algorithm, $Expected) {
    if (!(Test-Path -LiteralPath $Destination)) {
        Invoke-WebRequest -Uri $Url -OutFile $Destination
    }
    $actual = (Get-FileHash -LiteralPath $Destination -Algorithm $Algorithm).Hash.ToLowerInvariant()
    if ($actual -ne $Expected) { throw "Checksum mismatch for tool archive; preserve and investigate: $Destination" }
}

$jdkDir = Join-Path $toolsDir 'jdk-21.0.13+9'
if (!(Test-Path -LiteralPath (Join-Path $jdkDir 'bin\java.exe'))) {
    $archive = Join-Path $toolsDir 'jdk.zip'
    Get-VerifiedArchive 'https://github.com/adoptium/temurin21-binaries/releases/download/jdk-21.0.13%2B9/OpenJDK21U-jdk_x64_windows_hotspot_21.0.13_9.zip' $archive SHA256 'a4dbaa05fca4bd89d84584e58c459bd732efebb1722af80ab13c6516832004f9'
    Expand-Archive -LiteralPath $archive -DestinationPath $toolsDir -Force
}
$mavenDir = Join-Path $toolsDir 'apache-maven-3.9.11'
if (!(Test-Path -LiteralPath (Join-Path $mavenDir 'bin\mvn.cmd'))) {
    $archive = Join-Path $toolsDir 'maven.zip'
    Get-VerifiedArchive 'https://repo.maven.apache.org/maven2/org/apache/maven/apache-maven/3.9.11/apache-maven-3.9.11-bin.zip' $archive SHA512 '03e2d65d4483a3396980629f260e25cac0d8b6f7f2791e4dc20bc83f9514db8d0f05b0479e699a5f34679250c49c8e52e961262ded468a20de0be254d8207076'
    Expand-Archive -LiteralPath $archive -DestinationPath $toolsDir -Force
}
Write-Host 'Project-local Temurin 21.0.13+9 and Maven 3.9.11 ready. Global Java settings unchanged.'
