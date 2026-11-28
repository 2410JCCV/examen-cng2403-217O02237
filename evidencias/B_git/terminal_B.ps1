cd C:\Users\lechu\Desktop\examen-cng2403-217O02237
Write-Host "=== GIT REMOTE / LOG / RAMAS ===" -ForegroundColor Cyan
git remote -v
git branch -a
git log --oneline --decorate -6
Write-Host "`n=== ISSUE Y PR ===" -ForegroundColor Cyan
Write-Host "Issue: https://github.com/2410JCCV/examen-cng2403-217O02237/issues/1"
Write-Host "PR:    https://github.com/2410JCCV/examen-cng2403-217O02237/pull/2 (merged)"
Write-Host "`n=== REPO DESECHABLE ===" -ForegroundColor Cyan
Write-Host "Creado: https://github.com/2410JCCV/examen-borrado-217O02237"
Write-Host "Clonado localmente en: $env:USERPROFILE\Desktop\examen-borrado-217O02237-local"
Write-Host "Intento de borrado remoto por API: 403 Must have admin rights to Repository"
Write-Host "Copia local sigue disponible:"
Get-ChildItem "$env:USERPROFILE\Desktop\examen-borrado-217O02237-local" | Select Name
