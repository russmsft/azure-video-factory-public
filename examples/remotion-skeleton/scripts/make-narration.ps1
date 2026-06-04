[CmdletBinding()]
param(
  [string]$Text = "Welcome to the Azure Video Factory demo. This narration was generated locally using Windows speech synthesis as a stand-in for Azure Custom Neural Voice.",
  [string]$Out  = "public/narration.wav"
)

Add-Type -AssemblyName System.Speech
$synth = New-Object System.Speech.Synthesis.SpeechSynthesizer
$abs   = [System.IO.Path]::GetFullPath((Join-Path (Get-Location) $Out))
$dir   = [System.IO.Path]::GetDirectoryName($abs)
if (-not (Test-Path $dir)) { New-Item -ItemType Directory -Force -Path $dir | Out-Null }
$synth.SetOutputToWaveFile($abs)
$synth.Speak($Text)
$synth.Dispose()
Write-Host "Wrote $abs"
