cd C:\Users\lechu\Desktop\examen-cng2403-217O02237
Write-Host "=== MODELO.IPYNB - RESUMEN DE EJECUCION ===" -ForegroundColor Cyan
py -3.11 -c "import json; nb=json.load(open('modelo.ipynb',encoding='utf-8')); 
# print key outputs
for i,c in enumerate(nb['cells']):
  if c['cell_type']=='code':
    for o in c.get('outputs',[]):
      if o.get('output_type')=='stream':
        t=''.join(o.get('text',''))
        if any(k in t for k in ['Entrenamiento','Prueba','Árbol','Random Forest','Modelo seleccionado','Exactitud media','reservado']):
          print(t.strip())
      if o.get('output_type')=='execute_result':
        txt=''.join(o['data'].get('text/plain',[]))
        if 'Algoritmo' in txt:
          print(txt.strip())"
