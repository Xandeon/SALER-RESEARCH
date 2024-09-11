# This script modifies the default header since linking the library was such a pain in scons 
# this will almost certainly fuck someone over in the future so if that is you am
# dearly, dearly sorry. 

$baseDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$headerFile = Join-Path $baseDir "examples\SALERScope\commands.pb-c.h"
$tempFile = Join-Path $baseDir "examples\SALERScope\temp.pb-c.h"

if (Test-Path $headerFile) {
    Get-Content $headerFile | ForEach-Object {
        $_ -replace '<protobuf-c/protobuf-c.h>', '"protobuf-c.h"'
    } | Set-Content $tempFile

    Move-Item -Force $tempFile $headerFile
    Write-Host "Protobuf Header Modification complete."
} else {
    Write-Host "Error: Header file not found."
    exit 1
}
