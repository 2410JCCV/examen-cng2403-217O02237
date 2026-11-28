$ErrorActionPreference = "Continue"
cd "C:\Users\lechu\Desktop\examen-cng2403-217O02237"
Write-Host "=== IMAGEN CONSTRUIDA ===" -ForegroundColor Cyan
docker image ls portal-analisis:217O02237
Write-Host "`n=== CONTENEDORES ANTES DE DETENER ===" -ForegroundColor Cyan
Get-Content evidencias\A_docker\docker_ps_antes_detener.txt
Write-Host "`n=== DETENCION DE PORTAL-8082 ===" -ForegroundColor Cyan
Get-Content evidencias\A_docker\docker_stop_8082.txt
Get-Content evidencias\A_docker\docker_ps_despues_detener.txt
Write-Host "Comprobacion durante detencion:" -ForegroundColor Yellow
Get-Content evidencias\A_docker\check_durante_detencion.txt
Write-Host "`n=== RECUPERACION DE PORTAL-8082 ===" -ForegroundColor Cyan
Get-Content evidencias\A_docker\docker_start_8082.txt
Get-Content evidencias\A_docker\docker_ps_despues_recuperar.txt
Write-Host "Comprobacion despues de recuperar:" -ForegroundColor Yellow
Get-Content evidencias\A_docker\check_despues_recuperar.txt
