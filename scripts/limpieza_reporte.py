"""
Etapa C: preparacion de datos y reporte de demanda.
Ejecutar desde la raiz del proyecto:
    py -3.11 scripts/limpieza_reporte.py
"""
from pathlib import Path
import json
import textwrap

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import FancyBboxPatch
import pandas as pd

BASE = Path(__file__).resolve().parent.parent
ORIGINAL = BASE / "ventas_original.csv"
LIMPIO = BASE / "ventas_limpias.csv"
REPORTE_PDF = BASE / "reporte.pdf"
REPORTE_PNG = BASE / "reporte.png"
EVIDENCIAS = BASE / "evidencias" / "C_datos"
EVIDENCIAS.mkdir(parents=True, exist_ok=True)

NAVY = "#0B1F3A"
NAVY_2 = "#12345C"
TEAL = "#17B6A7"
SKY = "#58C7E8"
GOLD = "#F2B544"
MUTED = "#5E7186"
LIGHT = "#F4F7FB"
WHITE = "#FFFFFF"


def cargar_y_limpiar():
    """Conserva el original y devuelve una copia limpia con trazabilidad."""
    original = pd.read_csv(ORIGINAL, dtype={"sucursal": str})
    filas_antes = len(original)
    print(f"Filas antes de limpiar: {filas_antes}")
    print("Tipos originales:")
    print(original.dtypes.to_string())

    limpio = original.copy()

    # 1) Duplicados por id: conservar la primera aparicion
    duplicados = int(limpio.duplicated(subset="id").sum())
    limpio = limpio.drop_duplicates(subset="id", keep="first")

    # 2) Registros sin visitas previas
    faltantes = int(limpio["visitas_prev"].isna().sum())
    limpio = limpio.dropna(subset=["visitas_prev"])

    # 3) Normalizar nombres de sucursal
    limpio["sucursal"] = (
        limpio["sucursal"].astype(str).str.strip().str.title().replace({"Centro": "Centro", "Norte": "Norte", "Sur": "Sur"})
    )

    # 4) Tipos numericos correctos
    for col in ["id", "visitas_prev", "unidades_prev", "precio", "demanda_alta"]:
        limpio[col] = pd.to_numeric(limpio[col], errors="raise")
    limpio["id"] = limpio["id"].astype("int64")
    limpio["visitas_prev"] = limpio["visitas_prev"].astype("int64")
    limpio["unidades_prev"] = limpio["unidades_prev"].astype("int64")
    limpio["precio"] = limpio["precio"].astype("int64")
    limpio["demanda_alta"] = limpio["demanda_alta"].astype("int64")

    # 5) Variable derivada
    limpio["ingreso_previo"] = limpio["unidades_prev"] * limpio["precio"]

    # Orden de columnas y guardado
    limpio = limpio[["id", "sucursal", "visitas_prev", "unidades_prev", "precio", "demanda_alta", "ingreso_previo"]]
    limpio.to_csv(LIMPIO, index=False, sep=",", decimal=".", encoding="utf-8")
    filas_despues = len(limpio)

    print(f"Duplicados eliminados por id: {duplicados}")
    print(f"Registros sin visitas_prev eliminados: {faltantes}")
    print(f"Filas despues de limpiar: {filas_despues}")
    print("\nTipos finales:")
    print(limpio.dtypes.to_string())
    print("\nPrimeras filas limpias:")
    print(limpio.head(8).to_string(index=False))
    print("\nSucursales normalizadas:", sorted(limpio["sucursal"].unique()))

    resumen = {
        "filas_antes": filas_antes,
        "duplicados_eliminados": duplicados,
        "faltantes_eliminados": faltantes,
        "filas_despues": filas_despues,
        "sucursales": sorted(limpio["sucursal"].unique().tolist()),
    }
    (EVIDENCIAS / "resumen_limpieza.json").write_text(json.dumps(resumen, indent=2, ensure_ascii=False), encoding="utf-8")
    return limpio, resumen


def calcular_indicadores(df):
    total_unidades = int(df["unidades_prev"].sum())
    ingreso_total = int(df["ingreso_previo"].sum())
    pct_alta = float(df["demanda_alta"].mean() * 100)
    conteo = df["demanda_alta"].value_counts().sort_index()
    por_sucursal = (
        df.groupby("sucursal", as_index=False)
        .agg(observaciones=("id", "count"), unidades=("unidades_prev", "sum"), ingreso=("ingreso_previo", "sum"))
        .sort_values("ingreso", ascending=False)
    )

    metricas = {
        "unidades_previas_totales": total_unidades,
        "ingreso_previo_total_mxn": ingreso_total,
        "porcentaje_demanda_alta": round(pct_alta, 1),
        "conteo_demanda_alta": {str(k): int(v) for k, v in conteo.items()},
        "por_sucursal": por_sucursal.to_dict(orient="records"),
    }
    (EVIDENCIAS / "metricas.json").write_text(json.dumps(metricas, indent=2, ensure_ascii=False), encoding="utf-8")
    print("\nIndicadores:")
    print(f"Unidades previas totales: {total_unidades}")
    print(f"Ingreso previo total: ${ingreso_total:,.0f} MXN")
    print(f"Porcentaje de demanda alta: {pct_alta:.1f}%")
    print("\nIngreso por sucursal:")
    print(por_sucursal.to_string(index=False))
    return metricas, por_sucursal, conteo


def kpi_box(fig, x, y, w, h, label, value, unit, color):
    """Tarjeta KPI dibujada en coordenadas de la figura (sin recortes)."""
    fig.patches.append(
        FancyBboxPatch(
            (x, y), w, h, boxstyle="round,pad=0.006,rounding_size=0.012",
            linewidth=0.8, edgecolor="#DCE5EE", facecolor="#F7FAFD",
            transform=fig.transFigure, zorder=2,
        )
    )
    fig.patches.append(
        FancyBboxPatch(
            (x, y), 0.008, h, boxstyle="square,pad=0", linewidth=0,
            facecolor=color, transform=fig.transFigure, zorder=3,
        )
    )
    fig.text(x + 0.022, y + h - 0.018, label.upper(), transform=fig.transFigure,
             fontsize=7.4, color=MUTED, fontweight="bold", va="top")
    fig.text(x + 0.022, y + 0.032, value, transform=fig.transFigure,
             fontsize=21, color=NAVY, fontweight="bold", va="bottom")
    fig.text(x + 0.022, y + 0.012, unit, transform=fig.transFigure,
             fontsize=7.4, color=MUTED, va="bottom")


def crear_graficas(df, por_sucursal, conteo):
    # Grafica 1: ingreso previo por sucursal
    fig1, ax1 = plt.subplots(figsize=(6.4, 3.8), dpi=200)
    colores = [TEAL, SKY, GOLD]
    bars = ax1.bar(por_sucursal["sucursal"], por_sucursal["ingreso"], color=colores, width=0.58, zorder=3)
    ax1.set_title("Ingreso previo por sucursal", fontsize=14, fontweight="bold", color=NAVY, pad=12)
    ax1.set_xlabel("Sucursal", fontsize=10, color=MUTED)
    ax1.set_ylabel("Ingreso previo (MXN)", fontsize=10, color=MUTED)
    ax1.grid(axis="y", color="#DCE5EE", linewidth=0.8, zorder=0)
    ax1.set_axisbelow(True)
    ax1.spines[["top", "right"]].set_visible(False)
    ax1.tick_params(colors=MUTED, labelsize=9)
    ax1.set_ylim(0, max(por_sucursal["ingreso"]) * 1.18)
    for bar, val in zip(bars, por_sucursal["ingreso"]):
        ax1.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + max(por_sucursal["ingreso"]) * 0.025,
                 f"${val:,.0f}", ha="center", va="bottom", fontsize=9, color=NAVY, fontweight="bold")
    fig1.tight_layout()
    fig1.savefig(EVIDENCIAS / "grafica_ingreso_por_sucursal.png", bbox_inches="tight", facecolor=WHITE)
    fig1.savefig(BASE / "grafica_ingreso_por_sucursal.png", bbox_inches="tight", facecolor=WHITE)

    # Grafica 2: observaciones de demanda alta y no alta
    fig2, ax2 = plt.subplots(figsize=(6.4, 3.8), dpi=200)
    etiquetas = ["No alta (0)", "Alta (1)"]
    valores = [int(conteo.get(0, 0)), int(conteo.get(1, 0))]
    bars2 = ax2.bar(etiquetas, valores, color=[SKY, TEAL], width=0.52, zorder=3)
    ax2.set_title("Observaciones por nivel de demanda", fontsize=14, fontweight="bold", color=NAVY, pad=12)
    ax2.set_xlabel("Clase de demanda", fontsize=10, color=MUTED)
    ax2.set_ylabel("Número de observaciones", fontsize=10, color=MUTED)
    ax2.grid(axis="y", color="#DCE5EE", linewidth=0.8, zorder=0)
    ax2.set_axisbelow(True)
    ax2.spines[["top", "right"]].set_visible(False)
    ax2.tick_params(colors=MUTED, labelsize=9)
    ax2.set_ylim(0, max(valores) * 1.22)
    total = sum(valores)
    for bar, val in zip(bars2, valores):
        ax2.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + max(valores) * 0.03,
                 f"{val} ({val / total * 100:.0f} %)", ha="center", va="bottom",
                 fontsize=9, color=NAVY, fontweight="bold")
    fig2.tight_layout()
    fig2.savefig(EVIDENCIAS / "grafica_demanda_alta.png", bbox_inches="tight", facecolor=WHITE)
    fig2.savefig(BASE / "grafica_demanda_alta.png", bbox_inches="tight", facecolor=WHITE)
    return fig1, fig2


def crear_reporte(df, resumen, metricas, por_sucursal, conteo):
    fig = plt.figure(figsize=(8.27, 11.69), dpi=200)  # A4 vertical
    fig.patch.set_facecolor(WHITE)

    # Encabezado
    fig.patches.append(plt.Rectangle((0, 0.86), 1, 0.14, transform=fig.transFigure,
                                     facecolor=NAVY, edgecolor="none", zorder=0))
    fig.text(0.06, 0.965, "REPORTE DE DEMANDA", color=TEAL, fontsize=10, fontweight="bold", va="top")
    fig.text(0.06, 0.938, "Análisis comercial del periodo previo", color=WHITE,
             fontsize=18, fontweight="bold", va="top")
    fig.text(0.06, 0.905, "Datos sintéticos · Examen práctico CNG2403", color="#C9D8E8",
             fontsize=9, va="top")
    fig.text(0.94, 0.962, "ITSSX · 08AS", color="#C9D8E8", fontsize=8, ha="right", va="top")
    fig.text(0.94, 0.940, "Juan Carlos Carrillo Viveros", color=WHITE, fontsize=8, ha="right", va="top")
    fig.text(0.94, 0.918, "Matrícula 217O02237", color="#C9D8E8", fontsize=8, ha="right", va="top")

    # Tarjetas KPI
    kpi_box(fig, 0.055, 0.715, 0.27, 0.115, "Unidades previas totales",
            f"{metricas['unidades_previas_totales']:,}", "unidades", TEAL)
    kpi_box(fig, 0.365, 0.715, 0.27, 0.115, "Ingreso previo total",
            f"${metricas['ingreso_previo_total_mxn']:,}", "MXN", SKY)
    kpi_box(fig, 0.675, 0.715, 0.27, 0.115, "Demanda alta",
            f"{metricas['porcentaje_demanda_alta']:.1f} %",
            f"{metricas['conteo_demanda_alta']['1']} de {resumen['filas_despues']} observaciones", GOLD)

    # Graficas
    ax_g1 = fig.add_axes([0.06, 0.40, 0.41, 0.25])
    ax_g2 = fig.add_axes([0.53, 0.40, 0.41, 0.25])

    colores = [TEAL, SKY, GOLD]
    bars = ax_g1.bar(por_sucursal["sucursal"], por_sucursal["ingreso"], color=colores, width=0.58, zorder=3)
    ax_g1.set_title("Ingreso previo por sucursal", fontsize=12, fontweight="bold", color=NAVY, pad=9)
    ax_g1.set_ylabel("Ingreso previo (MXN)", fontsize=8.5, color=MUTED)
    ax_g1.set_xlabel("Sucursal", fontsize=8.5, color=MUTED)
    ax_g1.grid(axis="y", color="#DCE5EE", linewidth=0.8, zorder=0); ax_g1.set_axisbelow(True)
    ax_g1.spines[["top", "right"]].set_visible(False)
    ax_g1.tick_params(colors=MUTED, labelsize=8)
    ax_g1.set_ylim(0, max(por_sucursal["ingreso"]) * 1.20)
    for bar, val in zip(bars, por_sucursal["ingreso"]):
        ax_g1.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + max(por_sucursal["ingreso"]) * 0.025,
                   f"${val:,.0f}", ha="center", va="bottom", fontsize=7.5, color=NAVY, fontweight="bold")

    etiquetas = ["No alta (0)", "Alta (1)"]
    valores = [int(conteo.get(0, 0)), int(conteo.get(1, 0))]
    bars2 = ax_g2.bar(etiquetas, valores, color=[SKY, TEAL], width=0.52, zorder=3)
    ax_g2.set_title("Observaciones por nivel de demanda", fontsize=12, fontweight="bold", color=NAVY, pad=9)
    ax_g2.set_ylabel("Número de observaciones", fontsize=8.5, color=MUTED)
    ax_g2.set_xlabel("Clase de demanda", fontsize=8.5, color=MUTED)
    ax_g2.grid(axis="y", color="#DCE5EE", linewidth=0.8, zorder=0); ax_g2.set_axisbelow(True)
    ax_g2.spines[["top", "right"]].set_visible(False)
    ax_g2.tick_params(colors=MUTED, labelsize=8)
    ax_g2.set_ylim(0, max(valores) * 1.25)
    total = sum(valores)
    for bar, val in zip(bars2, valores):
        ax_g2.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + max(valores) * 0.03,
                   f"{val} ({val / total * 100:.0f} %)", ha="center", va="bottom",
                   fontsize=7.5, color=NAVY, fontweight="bold")

    # Conclusion
    fig.patches.append(plt.Rectangle((0.055, 0.195), 0.89, 0.155, transform=fig.transFigure,
                                     facecolor=LIGHT, edgecolor="#DCE5EE", linewidth=0.8, zorder=0))
    fig.text(0.075, 0.330, "Conclusión", color=NAVY, fontsize=11, fontweight="bold", va="top")
    conclusion = (
        "Las tres sucursales aportan un ingreso previo muy parecido: Norte lidera con "
        f"\\${por_sucursal.iloc[0]['ingreso']:,.0f} MXN, seguida por Sur (\\${por_sucursal.iloc[1]['ingreso']:,.0f}) "
        f"y Centro (\\${por_sucursal.iloc[2]['ingreso']:,.0f}). La demanda está equilibrada: "
        f"{conteo.get(1, 0)} de {total} observaciones ({metricas['porcentaje_demanda_alta']:.1f} %) "
        "se clasificaron como demanda alta. El ingreso no depende de una sola sucursal, por lo "
        "que conviene mantener surtido y seguimiento en las tres y usar el modelo de la etapa D "
        "para anticipar la demanda."
    )
    fig.text(0.075, 0.307, textwrap.fill(conclusion, width=104), color="#33475B",
             fontsize=8.6, va="top", linespacing=1.55, ha="left")

    # Ficha tecnica
    fig.text(0.06, 0.168, "Ficha técnica", color=NAVY, fontsize=9.5, fontweight="bold", va="top")
    ficha = (
        f"Registros originales: {resumen['filas_antes']} · Duplicados por id eliminados: {resumen['duplicados_eliminados']} · "
        f"Registros sin visitas: {resumen['faltantes_eliminados']} · Registros limpios: {resumen['filas_despues']}. "
        "Limpieza: deduplicación por id, descarte de visitas faltantes, normalización de sucursales y tipos numéricos. "
        "Ingreso previo = unidades_prev × precio. Fuente: ventas_original.csv; salida: ventas_limpias.csv. "
        "Visualización cloud sugerida: Looker Studio (gratuita) para compartir el reporte sin publicar los datos."
    )
    fig.text(0.06, 0.148, textwrap.fill(ficha, width=118), color=MUTED,
             fontsize=7.2, va="top", linespacing=1.45)
    fig.text(0.055, 0.045, "Datos sintéticos con fines didácticos · No representan desempeño comercial real.",
             color=MUTED, fontsize=7.2, va="bottom")
    fig.text(0.945, 0.045, "Página 1 de 1", color=MUTED, fontsize=7.2, ha="right", va="bottom")

    fig.savefig(REPORTE_PDF, format="pdf", facecolor=WHITE)
    fig.savefig(REPORTE_PNG, format="png", dpi=200, facecolor=WHITE)
    fig.savefig(EVIDENCIAS / "reporte_preview.png", format="png", dpi=200, facecolor=WHITE)
    plt.close(fig)


def main():
    plt.rcParams["font.family"] = "DejaVu Sans"
    df, resumen = cargar_y_limpiar()
    metricas, por_sucursal, conteo = calcular_indicadores(df)
    crear_graficas(df, por_sucursal, conteo)
    crear_reporte(df, resumen, metricas, por_sucursal, conteo)
    print(f"\nReporte generado: {REPORTE_PDF.name} y {REPORTE_PNG.name}")
    print(f"Datos limpios: {LIMPIO.name}")


if __name__ == "__main__":
    main()
