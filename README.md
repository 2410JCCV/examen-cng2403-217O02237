# Portal de análisis comercial · Examen CNG2403

Portal web reproducible para concentrar indicadores de ventas y demanda, desarrollado
como parte del Examen práctico 3 de Ingeniería en Sistemas Computacionales.

- **Alumno:** Juan Carlos Carrillo Viveros
- **Matrícula:** 217O02237
- **Grupo:** 08AS
- **Repositorio:** https://github.com/2410JCCV/examen-cng2403-217O02237

## Contenido

| Archivo / carpeta | Descripción |
|---|---|
| `index.html` | Portal con título, descripción y tres espacios para indicadores. |
| `Dockerfile` | Imagen propia basada en `nginx:alpine`. |
| `arquitectura.md` | Esquema del portal en un clúster con plano de control, dos nodos, tres réplicas y servicio. |
| `ventas_original.csv` | Datos originales del caso (sin modificar). |
| `ventas_limpias.csv` | Datos depurados y con `ingreso_previo`. |
| `reporte.pdf` / `reporte.png` | Reporte de demanda con indicadores y gráficas. |
| `reporte_datos.ipynb` | Notebook de preparación de datos y reporte (etapa C). |
| `modelo.ipynb` | Notebook del clasificador y comparación de algoritmos (etapa D). |
| `evidencias/` | Capturas y documentos de evidencia A, B, C y D. |

## Requisitos

- Docker Desktop iniciado.
- Git (opcional, para reproducir el historial).
- Python 3.11 con `pandas`, `numpy`, `matplotlib`, `scikit-learn`, `nbformat`,
  `nbclient` y `python-docx` (solo para regenerar datos, reporte y notebook).

## Ejecutar el portal con Docker

Desde la raíz del proyecto:

```powershell
docker build -t portal-analisis:217O02237 .
docker run -d --name portal-8081 -p 8081:80 portal-analisis:217O02237
docker run -d --name portal-8082 -p 8082:80 portal-analisis:217O02237
```

Abrir en el navegador:

- http://localhost:8081
- http://localhost:8082

Comprobar los contenedores:

```powershell
docker ps
```

Detener uno y comprobar que el otro sigue disponible:

```powershell
docker stop portal-8082
docker ps
docker start portal-8082
docker ps
```

## Preparar datos y reporte

```powershell
py -3.11 scripts\limpieza_reporte.py
```

El script conserva `ventas_original.csv`, genera `ventas_limpias.csv`, imprime el conteo
de filas antes y después, calcula los indicadores y produce `reporte.pdf` y
`reporte.png`.

## Ejecutar el notebook del modelo

Abrir `modelo.ipynb` en Jupyter o Google Colab y ejecutar todas las celdas. El notebook:

1. Carga `ventas_limpias.csv` y verifica valores nulos.
2. Define `X` con `visitas_prev`, `unidades_prev` y `precio`; `y` con `demanda_alta`.
3. Divide 75 % entrenamiento y 25 % prueba con estratificación y `random_state=42`.
4. Compara árbol de decisión y Random Forest con validación cruzada de 3 particiones.
5. Selecciona automáticamente el modelo con mayor exactitud media y lo entrena.

## Nota sobre datos

Los registros son sintéticos y didácticos. El modelo no demuestra desempeño comercial
real; el conjunto de prueba se reserva para una evaluación posterior.
