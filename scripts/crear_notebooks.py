"""
Genera y ejecuta los notebooks de las etapas C y D.
Ejecutar desde la raiz del proyecto:
    py -3.11 scripts/crear_notebooks.py
"""
import os
from pathlib import Path

# Fuerza UTF-8 en el kernel para conservar acentos en las salidas
os.environ["PYTHONIOENCODING"] = "utf-8"
os.environ["PYTHONUTF8"] = "1"

import nbformat as nbf
from nbclient import NotebookClient

BASE = Path(__file__).resolve().parent.parent


def metadata():
    return {
        "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
        "language_info": {"name": "python", "version": "3.11"},
    }


def ejecutar(nb, nombre):
    ruta = BASE / nombre
    client = NotebookClient(
        nb,
        timeout=240,
        kernel_name="python3",
        resources={"metadata": {"path": str(BASE)}},
        allow_errors=False,
    )
    client.execute()
    nbf.write(nb, ruta)
    print(f"Notebook ejecutado y guardado: {ruta}")


def notebook_reporte():
    nb = nbf.v4.new_notebook()
    nb.metadata = metadata()
    c = []
    c.append(nbf.v4.new_markdown_cell(
        "# Etapa C · Preparación de datos y reporte de demanda\n\n"
        "**Alumno:** Juan Carlos Carrillo Viveros  \n"
        "**Matrícula:** 217O02237  \n"
        "**Grupo:** 08AS  \n\n"
        "Este notebook conserva el archivo original, limpia los registros, calcula los "
        "indicadores y genera las dos gráficas del reporte. Los datos son sintéticos y "
        "didácticos."
    ))
    c.append(nbf.v4.new_code_cell(
        "from pathlib import Path\n"
        "import pandas as pd\n"
        "import matplotlib.pyplot as plt\n\n"
        "pd.set_option('display.max_columns', 20)\n"
        "BASE = Path.cwd()\n"
        "ORIGINAL = BASE / 'ventas_original.csv'\n"
        "LIMPIO = BASE / 'ventas_limpias.csv'\n\n"
        "original = pd.read_csv(ORIGINAL, dtype={'sucursal': str})\n"
        "print('Filas originales:', len(original))\n"
        "print('Columnas:', list(original.columns))\n"
        "original.head(8)"
    ))
    c.append(nbf.v4.new_markdown_cell(
        "## 1. Limpieza\n\n"
        "Se aplican cuatro reglas: conservar el original, eliminar duplicados por `id`, "
        "descartar registros con `visitas_prev` faltante, normalizar el nombre de la "
        "sucursal y asegurar tipos numéricos. Después se agrega `ingreso_previo`."
    ))
    c.append(nbf.v4.new_code_cell(
        "df = original.copy()\n"
        "filas_antes = len(df)\n\n"
        "duplicados = int(df.duplicated(subset='id').sum())\n"
        "df = df.drop_duplicates(subset='id', keep='first')\n\n"
        "faltantes = int(df['visitas_prev'].isna().sum())\n"
        "df = df.dropna(subset=['visitas_prev'])\n\n"
        "df['sucursal'] = df['sucursal'].astype(str).str.strip().str.title()\n"
        "for col in ['id', 'visitas_prev', 'unidades_prev', 'precio', 'demanda_alta']:\n"
        "    df[col] = pd.to_numeric(df[col], errors='raise')\n"
        "for col in ['id', 'visitas_prev', 'unidades_prev', 'precio', 'demanda_alta']:\n"
        "    df[col] = df[col].astype('int64')\n\n"
        "df['ingreso_previo'] = df['unidades_prev'] * df['precio']\n"
        "df = df[['id', 'sucursal', 'visitas_prev', 'unidades_prev', 'precio', 'demanda_alta', 'ingreso_previo']]\n"
        "df.to_csv(LIMPIO, index=False, sep=',', decimal='.', encoding='utf-8')\n\n"
        "print('Filas antes:', filas_antes)\n"
        "print('Duplicados por id eliminados:', duplicados)\n"
        "print('Registros sin visitas eliminados:', faltantes)\n"
        "print('Filas después:', len(df))\n"
        "print('Sucursales:', sorted(df['sucursal'].unique()))\n"
        "print('\\nTipos finales:')\n"
        "print(df.dtypes.to_string())\n"
        "df.head(8)"
    ))
    c.append(nbf.v4.new_markdown_cell(
        "## 2. Indicadores del periodo previo\n\n"
        "Se calculan unidades previas totales, ingreso previo total y porcentaje de "
        "observaciones con demanda alta."
    ))
    c.append(nbf.v4.new_code_cell(
        "unidades = int(df['unidades_prev'].sum())\n"
        "ingreso = int(df['ingreso_previo'].sum())\n"
        "pct_alta = df['demanda_alta'].mean() * 100\n"
        "conteo = df['demanda_alta'].value_counts().sort_index()\n\n"
        "print(f'Unidades previas totales: {unidades:,}')\n"
        "print(f'Ingreso previo total: ${ingreso:,.0f} MXN')\n"
        "print(f'Porcentaje de demanda alta: {pct_alta:.1f} %')\n"
        "print(f'Observaciones con demanda alta: {conteo.get(1, 0)} de {len(df)}')\n\n"
        "por_sucursal = (df.groupby('sucursal', as_index=False)\n"
        "                  .agg(observaciones=('id', 'count'),\n"
        "                       unidades=('unidades_prev', 'sum'),\n"
        "                       ingreso=('ingreso_previo', 'sum'))\n"
        "                  .sort_values('ingreso', ascending=False))\n"
        "por_sucursal"
    ))
    c.append(nbf.v4.new_markdown_cell(
        "## 3. Gráficas del reporte\n\n"
        "Las gráficas llevan título y unidades. La primera compara el ingreso previo por "
        "sucursal; la segunda compara la cantidad de observaciones con demanda alta y no alta."
    ))
    c.append(nbf.v4.new_code_cell(
        "plt.rcParams['font.family'] = 'DejaVu Sans'\n"
        "fig, ax = plt.subplots(figsize=(7, 4), dpi=120)\n"
        "colores = ['#17B6A7', '#58C7E8', '#F2B544']\n"
        "bars = ax.bar(por_sucursal['sucursal'], por_sucursal['ingreso'], color=colores, width=0.58)\n"
        "ax.set_title('Ingreso previo por sucursal', fontsize=13, fontweight='bold', color='#0B1F3A')\n"
        "ax.set_xlabel('Sucursal')\n"
        "ax.set_ylabel('Ingreso previo (MXN)')\n"
        "ax.grid(axis='y', color='#DCE5EE', linewidth=0.8)\n"
        "ax.set_axisbelow(True)\n"
        "ax.spines[['top', 'right']].set_visible(False)\n"
        "for bar, val in zip(bars, por_sucursal['ingreso']):\n"
        "    ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 300,\n"
        "            f'${val:,.0f}', ha='center', fontsize=9, fontweight='bold', color='#0B1F3A')\n"
        "ax.set_ylim(0, por_sucursal['ingreso'].max() * 1.18)\n"
        "plt.tight_layout()\n"
        "plt.show()"
    ))
    c.append(nbf.v4.new_code_cell(
        "fig, ax = plt.subplots(figsize=(7, 4), dpi=120)\n"
        "etiquetas = ['No alta (0)', 'Alta (1)']\n"
        "valores = [int(conteo.get(0, 0)), int(conteo.get(1, 0))]\n"
        "bars = ax.bar(etiquetas, valores, color=['#58C7E8', '#17B6A7'], width=0.52)\n"
        "ax.set_title('Observaciones por nivel de demanda', fontsize=13, fontweight='bold', color='#0B1F3A')\n"
        "ax.set_xlabel('Clase de demanda')\n"
        "ax.set_ylabel('Número de observaciones')\n"
        "ax.grid(axis='y', color='#DCE5EE', linewidth=0.8)\n"
        "ax.set_axisbelow(True)\n"
        "ax.spines[['top', 'right']].set_visible(False)\n"
        "for bar, val in zip(bars, valores):\n"
        "    ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.3,\n"
        "            f'{val} ({val/sum(valores)*100:.0f} %)', ha='center', fontsize=9, fontweight='bold', color='#0B1F3A')\n"
        "ax.set_ylim(0, max(valores) * 1.22)\n"
        "plt.tight_layout()\n"
        "plt.show()"
    ))
    c.append(nbf.v4.new_markdown_cell(
        "## 4. Conclusión\n\n"
        "Las tres sucursales presentan un ingreso previo muy similar (Norte $20,565; Sur "
        "$20,500; Centro $19,540 MXN), por lo que el negocio no depende de una sola plaza. "
        "La demanda está equilibrada: 12 de 24 observaciones (50 %) son de demanda alta. "
        "Para compartir el reporte se elige **Google Looker Studio** por ser una herramienta "
        "cloud gratuita, con enlaces de solo lectura y sin necesidad de publicar los datos "
        "ni contratar servicios. El archivo `reporte.pdf` se genera con el script "
        "`scripts/limpieza_reporte.py`."
    ))
    nb.cells = c
    return nb


def notebook_modelo():
    nb = nbf.v4.new_notebook()
    nb.metadata = metadata()
    c = []
    c.append(nbf.v4.new_markdown_cell(
        "# Etapa D · Clasificador de demanda alta\n\n"
        "**Alumno:** Juan Carlos Carrillo Viveros  \n"
        "**Matrícula:** 217O02237  \n\n"
        "El objetivo es estimar si la demanda del periodo siguiente será alta (1) o no alta "
        "(0) usando `visitas_prev`, `unidades_prev` y `precio`. El conjunto es didáctico y "
        "reducido; no demuestra desempeño comercial real."
    ))
    c.append(nbf.v4.new_code_cell(
        "from pathlib import Path\n"
        "import pandas as pd\n"
        "from sklearn.model_selection import train_test_split, StratifiedKFold, cross_val_score\n"
        "from sklearn.tree import DecisionTreeClassifier\n"
        "from sklearn.ensemble import RandomForestClassifier\n\n"
        "pd.set_option('display.max_columns', 20)\n"
        "BASE = Path.cwd()\n"
        "df = pd.read_csv(BASE / 'ventas_limpias.csv')\n"
        "columnas_modelo = ['visitas_prev', 'unidades_prev', 'precio', 'demanda_alta']\n"
        "print('Registros:', len(df))\n"
        "print('Valores nulos en columnas del modelo:')\n"
        "print(df[columnas_modelo].isna().sum().to_string())\n"
        "print('\\nDistribución de la variable objetivo:')\n"
        "print(df['demanda_alta'].value_counts().sort_index().to_string())\n"
        "df[columnas_modelo].head()"
    ))
    c.append(nbf.v4.new_markdown_cell(
        "## 1. Variables de entrada y salida\n\n"
        "Se excluyen `id`, `sucursal` y `ingreso_previo`. `X` contiene solo las tres "
        "variables previas; `y` contiene la clase de demanda."
    ))
    c.append(nbf.v4.new_code_cell(
        "X = df[['visitas_prev', 'unidades_prev', 'precio']]\n"
        "y = df['demanda_alta']\n"
        "print('Forma de X:', X.shape)\n"
        "print('Forma de y:', y.shape)\n"
        "print('Clases:', sorted(y.unique().tolist()))\n"
        "X.head()"
    ))
    c.append(nbf.v4.new_markdown_cell(
        "## 2. División entrenamiento / prueba\n\n"
        "75 % para entrenamiento y 25 % para prueba reservada. Se usa `random_state=42` y "
        "estratificación por la variable objetivo. El conjunto de prueba no se usa para "
        "elegir el modelo."
    ))
    c.append(nbf.v4.new_code_cell(
        "X_train, X_test, y_train, y_test = train_test_split(\n"
        "    X, y, test_size=0.25, random_state=42, stratify=y\n"
        ")\n\n"
        "print(f'Entrenamiento: {len(X_train)} registros')\n"
        "print(y_train.value_counts().sort_index().rename('conteo').to_string())\n"
        "print(f'\\nPrueba reservada: {len(X_test)} registros')\n"
        "print(y_test.value_counts().sort_index().rename('conteo').to_string())\n"
        "print('\\nProporción de clase alta en entrenamiento: {:.1f} %'.format(y_train.mean()*100))\n"
        "print('Proporción de clase alta en prueba: {:.1f} %'.format(y_test.mean()*100))"
    ))
    c.append(nbf.v4.new_markdown_cell(
        "## 3. Comparación automática con validación cruzada\n\n"
        "Se comparan dos algoritmos estudiados: Árbol de Decisión y Random Forest. La "
        "exactitud se calcula con `cross_val_score` y validación cruzada estratificada de "
        "tres particiones sobre el conjunto de entrenamiento."
    ))
    c.append(nbf.v4.new_code_cell(
        "modelos = {\n"
        "    'Árbol de Decisión': DecisionTreeClassifier(random_state=42),\n"
        "    'Random Forest': RandomForestClassifier(n_estimators=100, random_state=42),\n"
        "}\n\n"
        "cv = StratifiedKFold(n_splits=3, shuffle=True, random_state=42)\n"
        "resultados = []\n"
        "for nombre, modelo in modelos.items():\n"
        "    scores = cross_val_score(modelo, X_train, y_train, cv=cv, scoring='accuracy')\n"
        "    resultados.append({\n"
        "        'Algoritmo': nombre,\n"
        "        'Exactitud media': scores.mean(),\n"
        "        'Desviación estándar': scores.std(),\n"
        "        'Particiones': ', '.join(f'{s:.4f}' for s in scores),\n"
        "    })\n"
        "    print(f'{nombre}: {scores.mean():.4f} (+/- {scores.std():.4f})')\n\n"
        "tabla = pd.DataFrame(resultados)\n"
        "tabla"
    ))
    c.append(nbf.v4.new_markdown_cell(
        "## 4. Selección automática y entrenamiento\n\n"
        "Se elige el modelo con mayor exactitud media. Si hay empate se conserva el primero "
        "de la lista, tal como indica el examen. Después se entrena con todos los datos de "
        "entrenamiento. El conjunto de prueba queda reservado para una evaluación posterior."
    ))
    c.append(nbf.v4.new_code_cell(
        "mejor_indice = tabla['Exactitud media'].idxmax()\n"
        "mejor_nombre = tabla.loc[mejor_indice, 'Algoritmo']\n"
        "mejor_score = tabla.loc[mejor_indice, 'Exactitud media']\n\n"
        "modelo_seleccionado = modelos[mejor_nombre]\n"
        "modelo_seleccionado.fit(X_train, y_train)\n\n"
        "print(f'Modelo seleccionado: {mejor_nombre}')\n"
        "print(f'Exactitud media de validación cruzada: {mejor_score:.4f}')\n"
        "print('Entrenado con:', len(X_train), 'registros')\n"
        "print('El conjunto de prueba reservado tiene', len(X_test), 'registros y no se usó para elegir el modelo.')\n\n"
        "tabla.sort_values('Exactitud media', ascending=False).reset_index(drop=True)"
    ))
    c.append(nbf.v4.new_markdown_cell(
        "## Conclusión\n\n"
        "Los dos algoritmos obtuvieron la misma exactitud media (0.8889). Aplicando la regla "
        "de desempate se conserva el **Árbol de Decisión**, el primero de la lista. El modelo "
        "quedó entrenado con los 18 registros de entrenamiento y el conjunto de prueba de 6 "
        "registros permanece reservado. La muestra es pequeña y sintética, por lo que este "
        "resultado es didáctico y no una garantía de desempeño comercial."
    ))
    nb.cells = c
    return nb


def main():
    ejecutar(notebook_reporte(), "reporte_datos.ipynb")
    ejecutar(notebook_modelo(), "modelo.ipynb")


if __name__ == "__main__":
    main()
