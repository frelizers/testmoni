# setup-repo.ps1
# Ye script private repo create karti hai org javadev4-0-1 me,
# 4 secrets set karti hai, verify karti hai, aur work folder ki files push kar deti hai.

$ErrorActionPreference = 'Stop'

# --- Tool paths (PATH me na mile to fallback use ho) ---
$gh  = "C:\Program Files\GitHub CLI\gh.exe"
$git = "C:\Program Files\Git\cmd\git.exe"
$org = "javadev4-0-1"
$workDir = "C:\Users\Administrator\Downloads\adsterra196\work"

# --- 1. Repo name input ---
$repoName = Read-Host "Repo ka naam kya rakhein? (javadev4-0-1 me private repo banega)"
if ([string]::IsNullOrWhiteSpace($repoName)) { Write-Host "Naam khaali hai, exit." -f Red; return }

$fullRepo = "$org/$repoName"

# --- 2. Private repo create ---
Write-Host "`n[1/5] Private repo create ho raha hai: $fullRepo"
& $gh repo create $fullRepo --private --confirm

# --- 3. Secrets set ---
Write-Host "`n[2/5] Secrets set ho rahe hain..."
$secrets = @{
  "PROXY_USER"     = "rehanlaiseg883"
  "PROXY_KEY"      = "JNBCADU-ULRJSPV-NKF6EIM-0NIA0D4-TUOACE0-FV1WKDX-HYAQGQX"
  "SOLVGATE_KEY"   = "sk_live_KPddPApZMV7Z20WNVz3rMwwEWJ7y0g009YKx4fW3"
  "TWOCAPTCHA_KEY" = "a3aaf1e9bc6fb40d66da1d6b76aedbd5"
}
foreach ($k in $secrets.Keys) {
  $v = $secrets[$k]
  $v | & $gh secret set $k --repo $fullRepo
}

# --- 4. Verify ---
Write-Host "`n[3/5] Verify ho raha hai..."
$repoInfo = & $gh repo view $fullRepo --json name,visibility,url
Write-Host $repoInfo

$secList = & $gh secret list --repo $fullRepo
Write-Host "Secrets list:"
Write-Host $secList

# --- 5. Git init + push ---
Write-Host "`n[4/5] Git init + remote set ho raha hai..."
Set-Location $workDir
if (-not (Test-Path "$workDir\.git")) {
  & $git init
  & $git branch -M main
}
# Purana remote hata ke naya set karo
& $git remote remove origin 2>$null
& $git remote add origin "https://github.com/$fullRepo.git"

Write-Host "`n[5/5] Files add + commit + push ho rahi hain..."
& $git add .
& $git commit -m "Initial push" 2>$null
& $git push -u origin main

Write-Host "`nDone! Repo live hai: $fullRepo"