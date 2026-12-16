# 重新打包两个期末提交压缩包（放入演示视频后运行）
# 用法：在 D:\mobile app 根目录执行 powershell -ExecutionPolicy Bypass -File tools\rebuild_zips.ps1
$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
$outDir = Join-Path $root "交付物"
$baseDir = Join-Path $outDir "基础版_Android移动终端应用开发技术"
$enhDir = Join-Path $outDir "增强版_移动互联网应用开发实战"

$baseZip = Join-Path $outDir "202405100117_王洲_Android2026期末_基础版.zip"
$enhZip = Join-Path $outDir "202405100117_王洲_Android2026期末_增强版.zip"

foreach ($z in @($baseZip, $enhZip)) { if (Test-Path $z) { Remove-Item $z -Force } }

if (Test-Path $baseDir) {
    Compress-Archive -Path (Join-Path $baseDir "*") -DestinationPath $baseZip -CompressionLevel Optimal
    Write-Host "基础版已打包: $baseZip" -ForegroundColor Green
}
if (Test-Path $enhDir) {
    Compress-Archive -Path (Join-Path $enhDir "*") -DestinationPath $enhZip -CompressionLevel Optimal
    Write-Host "增强版已打包: $enhZip" -ForegroundColor Green
}

Get-ChildItem $outDir -Filter *.zip | ForEach-Object {
    Write-Host ($_.Name + "  " + [math]::Round($_.Length / 1MB, 1) + " MB")
}