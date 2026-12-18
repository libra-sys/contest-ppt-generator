param([string]$Source,[string]$Output,[int]$Width=1920)
$ErrorActionPreference='Stop'
$src=Get-Item -LiteralPath $Source
if($src.Extension -ne '.pptx'){throw 'Expected pptx'}
$dest=New-Item -ItemType Directory -Path $Output
$app=New-Object -ComObject PowerPoint.Application
$applicationPath=''
$applicationName=''
$applicationVersion=''
try{$applicationPath=[string]$app.Path}catch{}
try{$applicationName=[string]$app.Name}catch{}
try{$applicationVersion=[string]$app.Version}catch{}
$engine='UNKNOWN'
if($applicationPath -match '(?i)kingsoft|wps|office6'){$engine='WPS compatibility COM'}
elseif($applicationPath -match '(?i)Microsoft Office'){$engine='Microsoft PowerPoint'}
$metadata=[ordered]@{engine=$engine;application_path=$applicationPath;reported_name=$applicationName;reported_version=$applicationVersion;com_progid='PowerPoint.Application';source=$src.FullName;status='STARTED'}
$metadataPath=Join-Path $dest.FullName 'render-engine.json'
$metadata | ConvertTo-Json | Set-Content -LiteralPath $metadataPath -Encoding UTF8
$doc=$null
try{
$doc=$app.Presentations.Open($src.FullName,-1,0,0)
$height=[int]($Width*$doc.PageSetup.SlideHeight/$doc.PageSetup.SlideWidth)
foreach($slide in $doc.Slides){
$slide.Export((Join-Path $dest.FullName "$($slide.SlideIndex).png"),'PNG',$Width,$height)
}
$doc.SaveAs((Join-Path $dest.FullName 'fonts.pdf'),32)
$metadata.status='EXPORTED'
$metadata.slide_count=$doc.Slides.Count
$metadata | ConvertTo-Json | Set-Content -LiteralPath $metadataPath -Encoding UTF8
}catch{
$metadata.status='FAILED'
$metadata.error=$_.Exception.Message
$metadata | ConvertTo-Json | Set-Content -LiteralPath $metadataPath -Encoding UTF8
throw
}finally{
if($null -ne $doc){try{$doc.Close()}catch{Write-Warning 'Export may have completed; presentation close failed. Check outputs and metadata.'}}
# Do not quit an application that may also contain user-open documents.
}
