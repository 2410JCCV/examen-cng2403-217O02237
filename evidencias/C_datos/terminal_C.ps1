cd C:\Users\lechu\Desktop\examen-cng2403-217O02237
Write-Host "=== LIMPIEZA Y REPORTE (ETAPA C) ===" -ForegroundColor Cyan
py -3.11 -c "import json; 
r=json.load(open('evidencias/C_datos/resumen_limpieza.json',encoding='utf-8'))
m=json.load(open('evidencias/C_datos/metricas.json',encoding='utf-8'))
print('Filas antes:', r['filas_antes'])
print('Duplicados eliminados:', r['duplicados_eliminados'])
print('Faltantes visitas eliminados:', r['faltantes_eliminados'])
print('Filas despues:', r['filas_despues'])
print('Sucursales:', r['sucursales'])
print('Unidades previas totales:', m['unidades_previas_totales'])
print('Ingreso previo total MXN:', m['ingreso_previo_total_mxn'])
print('Porcentaje demanda alta:', m['porcentaje_demanda_alta'])
print('Conteo demanda alta:', m['conteo_demanda_alta'])"
