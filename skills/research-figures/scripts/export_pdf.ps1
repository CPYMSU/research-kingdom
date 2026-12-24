# Export a Word file to PDF in a hidden Word of its own, so that a Word the author has open is neither used nor closed.
# Usage:  powershell -ExecutionPolicy Bypass -File export_pdf.ps1 -In copy.docx -Out copy.pdf
# Run one export at a time. Word can hang on a synchronised folder, so the script works on a copy in the temporary folder.
# If Word still hangs, it is ended after -Limit seconds and nothing is written.
param([Parameter(Mandatory)][string]$In, [Parameter(Mandatory)][string]$Out, [int]$Limit = 120)
$ErrorActionPreference = "Stop"
$source = (Resolve-Path -LiteralPath $In).Path
$target = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($Out)
$folder = Join-Path ([System.IO.Path]::GetTempPath()) ("export-" + [guid]::NewGuid().ToString("N"))
New-Item -ItemType Directory -Path $folder | Out-Null
[string]$copy = Join-Path $folder "in.docx"  # plain strings: Word hangs on the wrapped object that Join-Path returns
[string]$result = Join-Path $folder "out.pdf"
Copy-Item -LiteralPath $source -Destination $copy
$before = @(Get-Process WINWORD -ErrorAction SilentlyContinue | ForEach-Object { $_.Id })
$word = New-Object -ComObject Word.Application
$new = @(Get-Process WINWORD -ErrorAction SilentlyContinue | ForEach-Object { $_.Id } | Where-Object { $before -notcontains $_ })
if ($new.Count -ne 1 -or $word.Documents.Count -ne 0) {
    [System.Runtime.InteropServices.Marshal]::ReleaseComObject($word) | Out-Null
    throw "Word did not start on its own, so nothing was done. Close Word or try again."
}
$guard = Start-Job -ArgumentList $new[0], $Limit { param($id, $seconds) Start-Sleep $seconds; Stop-Process -Id $id -Force }
try {
    $word.Visible = $false
    $word.DisplayAlerts = 0
    $word.AutomationSecurity = 3  # macros off
    $document = $word.Documents.Open($copy, $false, $true, $false)
    $document.Repaginate()
    $pages = $document.ComputeStatistics(2)
    # 17 = PDF, 0 = for print, 0 = whole document, 0 = without markup, 1 = bookmarks from headings
    $document.ExportAsFixedFormat($result, 17, $false, 0, 0, 1, 1, 0, $true, $true, 1, $true, $true, $false)
    $document.Close($false)
    Copy-Item -LiteralPath $result -Destination $target -Force
    Write-Output "$pages pages: $target"
} finally {
    Remove-Job $guard -Force
    try { $word.Quit() } catch {}
    [System.Runtime.InteropServices.Marshal]::ReleaseComObject($word) | Out-Null
    Start-Sleep -Seconds 2
    if (Get-Process -Id $new[0] -ErrorAction SilentlyContinue) { Stop-Process -Id $new[0] -Force }  # only the Word started here
    Remove-Item -LiteralPath $folder -Recurse -Force
}
