param([string]$Source,[string]$Output,[int]$Width=1920)
$ErrorActionPreference='Stop'
$src=Get-Item -LiteralPath $Source
if($src.Extension -ne '.pptx'){throw 'Expected pptx'}
$dest=New-Item -ItemType Directory -Path $Output
$app=New-Object -ComObject PowerPoint.Application
$doc=$app.Presentations.Open($src.FullName,-1,0,0)
try{
$height=[int]($Width*$doc.PageSetup.SlideHeight/$doc.PageSetup.SlideWidth)
foreach($slide in $doc.Slides){
$slide.Export((Join-Path $dest.FullName "$($slide.SlideIndex).png"),'PNG',$Width,$height)
}
$doc.SaveAs((Join-Path $dest.FullName 'fonts.pdf'),32)
}finally{$doc.Close()}
