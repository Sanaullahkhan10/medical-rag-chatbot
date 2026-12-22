# Saves the Gemini API key into .env (hidden while pasting)
Set-Location (Split-Path $PSScriptRoot -Parent)
Start-Process "https://aistudio.google.com/apikey"    # open the key page
$secure = Read-Host "Paste your Gemini API key and press Enter" -AsSecureString
$key = [System.Net.NetworkCredential]::new("", $secure).Password.Trim()
"GEMINI_API_KEY=$key" | Set-Content .env -Encoding ASCII
Write-Host "Saved. Key length: $($key.Length)"
