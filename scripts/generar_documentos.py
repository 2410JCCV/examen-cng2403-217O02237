"""
Genera Evidencias_Examen_CNG2403.pdf, Plantilla_Word.docx y Plantilla_Presentacion.pptx.
"""
from pathlib import Path
from datetime import datetime

from docx import Document
from docx.shared import Inches, Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from pptx import Presentation
from pptx.util import Inches as PIn, Pt as PPt
from pptx.dml.color import RGBColor as PRGB
from pptx.enum.shapes import MSO_SHAPE
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import cm
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image as RLImage, PageBreak, Table, TableStyle, KeepTogether
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY

BASE = Path(__file__).resolve().parent.parent
EVD = BASE / "evidencias" / "documentos"
EVD.mkdir(parents=True, exist_ok=True)

ALUMNO = "Juan Carlos Carrillo Viveros"
MATRICULA = "217O02237"
GRUPO = "08AS"
FECHA = "28/11/2026"
REPO = "https://github.com/2410JCCV/examen-cng2403-217O02237"
NAVY = RGBColor(0x0B, 0x1F, 0x3A)
TEAL = RGBColor(0x17, 0xB6, 0xA7)
MUTED = RGBColor(0x5E, 0x71, 0x86)


def add_cover(doc):
    for _ in range(2):
        doc.add_paragraph("")
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("INSTITUTO TECNOLÓGICO SUPERIOR DE XALAPA\n")
    r.bold = True; r.font.size = Pt(16); r.font.color.rgb = NAVY
    r = p.add_run("Ingeniería en Sistemas Computacionales\n\n")
    r.font.size = Pt(13); r.font.color.rgb = MUTED
    r = p.add_run("Examen práctico 3\n")
    r.bold = True; r.font.size = Pt(28); r.font.color.rgb = NAVY
    r = p.add_run("Plataforma de análisis comercial\n\n")
    r.font.size = Pt(16); r.font.color.rgb = TEAL

    table = doc.add_table(rows=5, cols=2)
    table.style = "Light List Accent 1"
    data = [("Nombre", ALUMNO), ("Matrícula", MATRICULA), ("Grupo", GRUPO), ("Fecha", FECHA), ("Repositorio", REPO)]
    for i, (k, v) in enumerate(data):
        table.rows[i].cells[0].text = k
        table.rows[i].cells[1].text = v
        table.rows[i].cells[0].paragraphs[0].runs[0].bold = True
    doc.add_paragraph("")
    p = doc.add_paragraph("Evidencias ordenadas por secciones A, B, C y D.")
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.runs[0].font.color.rgb = MUTED
    doc.add_page_break()


def add_img(doc, path, caption, width=6.2):
    p = Path(path)
    if p.exists():
        doc.add_picture(str(p), width=Inches(width))
        last = doc.paragraphs[-1]
        last.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap = doc.add_paragraph(caption)
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap.runs[0].italic = True
    cap.runs[0].font.size = Pt(9)
    cap.runs[0].font.color.rgb = MUTED
    doc.add_paragraph("")


def add_section(doc, title, body, images):
    doc.add_heading(title, level=1)
    for para in body.split("\n\n"):
        p = doc.add_paragraph(para.strip())
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    for path, caption in images:
        add_img(doc, path, caption)
    doc.add_page_break()


def build_word():
    doc = Document()
    style = doc.styles['Normal']
    style.font.name = 'Calibri'
    style.font.size = Pt(11)
    add_cover(doc)
    doc.add_heading("Contenido de entrega", level=1)
    for item in [
        f"URL del repositorio principal: {REPO}",
        "PDF de evidencias con nombre, matrícula y capturas ordenadas A, B, C y D.",
        "Archivos incluidos en main: index.html, Dockerfile, arquitectura.md/.png, CSV, reporte, notebooks y evidencias.",
        "No se entregan credenciales.",
    ]:
        doc.add_paragraph(item, style='List Bullet')
    doc.add_page_break()

    add_section(doc, "A. Contenedores y orquestación",
        "Se construyó la imagen portal-analisis:217O02237 basada en nginx:alpine y se ejecutaron dos contenedores independientes (portal-8081 y portal-8082) en los puertos 8081 y 8082. "
        "Se comprobó la disponibilidad de ambos, se detuvo portal-8082 verificando que portal-8081 siguió respondiendo (HTTP 200 / DOWN), y luego se recuperó portal-8082. "
        "Se incluye el esquema arquitectura.md/.png con plano de control, dos nodos, tres réplicas y servicio de balanceo, mostrando la reubicación de R3' ante falla del nodo 1.",
        [(BASE/"evidencias/A_docker/A_terminal_docker.png", "Figura A1. Imagen construida, contenedores activos, detención y recuperación."),
         (BASE/"evidencias/A_docker/A_navegador_ambos_puertos.png", "Figura A2. Navegador con ambos puertos (8081 y 8082)."),
         (BASE/"arquitectura.png", "Figura A3. Esquema de arquitectura en clúster y reubicación de réplica.")])

    add_section(doc, "B. Repositorios y control de versiones",
        "Se inicializó Git, se creó README.md y .gitignore, se realizó commit inicial y se publicó main en GitHub. "
        "Se creó la rama feature/analisis, el Issue #1 para reporte/modelo, y se integró mediante Pull Request #2 con comentario de revisión y merge. "
        "Se actualizó main local y se verificó el historial. Se creó el repositorio desechable examen-borrado-217O02237 con README, se clonó y se verificó la copia local tras intentar la eliminación remota; "
        "la API respondió 403 (Must have admin rights) aunque el token tiene scope repo, por lo que se conserva evidencia del intento y de la persistencia local.",
        [(BASE/"evidencias/B_git/B_repo_main.png", "Figura B1. Repositorio principal en GitHub."),
         (BASE/"evidencias/B_git/B_commits_main.png", "Figura B2. Historial de commits en main."),
         (BASE/"evidencias/B_git/B_issue_1.png", "Figura B3. Issue #1 de reporte/modelo."),
         (BASE/"evidencias/B_git/B_pr_2.png", "Figura B4. Pull Request #2 integrado.")])

    add_section(doc, "C. Preparación de datos y reporte",
        "Se importó ventas_original.csv (26 filas). Se eliminaron duplicados por id (1), se descartó el registro con visitas_prev faltante (1), se normalizaron sucursales y se verificaron tipos numéricos. "
        "Resultado: 24 filas limpias. Se agregó ingreso_previo = unidades_prev × precio. Indicadores: 661 unidades previas totales, $60,605 MXN de ingreso previo total y 50.0 % de observaciones con demanda alta. "
        "Se generaron las gráficas de ingreso por sucursal y observaciones por nivel de demanda. Herramienta cloud sugerida para compartir sin publicar datos: Google Looker Studio.",
        [(BASE/"evidencias/C_datos/resumen_limpieza.png", "Figura C1. Conteo antes/después y tipos (captura de salida).") if (BASE/"evidencias/C_datos/resumen_limpieza.png").exists() else (BASE/"reporte.png", "Figura C1. Reporte con indicadores y gráficas."),
         (BASE/"grafica_ingreso_por_sucursal.png", "Figura C2. Ingreso previo por sucursal (MXN)."),
         (BASE/"grafica_demanda_alta.png", "Figura C3. Observaciones por nivel de demanda.")])

    add_section(doc, "D. Creación automatizada de un modelo",
        "Se cargaron los datos limpios y se verificó ausencia de nulos en las columnas del modelo. X: visitas_prev, unidades_prev, precio; y: demanda_alta. "
        "Se dividió en 75 % entrenamiento (18 registros, 9/9) y 25 % prueba reservada (6 registros, 3/3) con random_state=42 y estratificación. "
        "Se compararon Árbol de Decisión y Random Forest con validación cruzada estratificada de 3 particiones sobre entrenamiento. Ambos obtuvieron exactitud media 0.8889; por regla de desempate se seleccionó Árbol de Decisión. "
        "El modelo seleccionado se entrenó con todo el entrenamiento; el conjunto de prueba quedó reservado.",
        [(BASE/"evidencias/D_modelo/modelo_resultado.png", "Figura D1. Resultado de comparación y modelo seleccionado.") if (BASE/"evidencias/D_modelo/modelo_resultado.png").exists() else (BASE/"reporte.png", "Figura D1. Evidencia de reporte/modelo.")])

    out = EVD / "Plantilla_Word_Evidencias.docx"
    doc.save(out)
    print(out)


def build_ppt():
    prs = Presentation()
    prs.slide_width = PIn(13.333)
    prs.slide_height = PIn(7.5)

    def add_title_slide(title, subtitle):
        slide = prs.slides.add_slide(prs.slide_layouts[6])
        bg = slide.background.fill; bg.solid(); bg.fore_color.rgb = PRGB(0x0B,0x1F,0x3A)
        tx = slide.shapes.add_textbox(PIn(0.8), PIn(2.2), PIn(11), PIn(1.2))
        p = tx.text_frame.paragraphs[0]; p.text = title; p.font.size = PPt(40); p.font.bold = True; p.font.color.rgb = PRGB(255,255,255)
        tx2 = slide.shapes.add_textbox(PIn(0.8), PIn(3.5), PIn(11), PIn(1.5))
        p = tx2.text_frame.paragraphs[0]; p.text = subtitle; p.font.size = PPt(20); p.font.color.rgb = PRGB(0xC9,0xD8,0xE8)

    def add_content(title, bullets, image=None):
        slide = prs.slides.add_slide(prs.slide_layouts[6])
        bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, PIn(13.333), PIn(1.0))
        bar.fill.solid(); bar.fill.fore_color.rgb = PRGB(0x0B,0x1F,0x3A); bar.line.fill.background()
        tx = slide.shapes.add_textbox(PIn(0.6), PIn(0.2), PIn(12), PIn(0.6))
        p = tx.text_frame.paragraphs[0]; p.text = title; p.font.size = PPt(28); p.font.bold = True; p.font.color.rgb = PRGB(255,255,255)
        left = PIn(0.6); top = PIn(1.3); width = PIn(6.0) if image and Path(image).exists() else PIn(12.0)
        tb = slide.shapes.add_textbox(left, top, width, PIn(5.5))
        tf = tb.text_frame; tf.word_wrap = True
        for i, b in enumerate(bullets):
            p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            p.text = b; p.font.size = PPt(18); p.font.color.rgb = PRGB(0x33,0x47,0x5B); p.space_after = PPt(8)
        if image and Path(image).exists():
            slide.shapes.add_picture(str(image), PIn(6.9), PIn(1.3), height=PIn(5.2))

    add_title_slide("Examen práctico 3 — Plataforma de análisis comercial",
                    f"{ALUMNO} · {MATRICULA} · Grupo {GRUPO} · {FECHA}\n{REPO}")
    add_content("A. Contenedores y orquestación", [
        "Imagen propia portal-analisis:217O02237 basada en nginx:alpine.",
        "Dos contenedores: portal-8081 (8081:80) y portal-8082 (8082:80).",
        "Prueba: se detuvo portal-8082 (8081=200, 8082=DOWN) y se recuperó (ambos 200).",
        "Arquitectura: plano de control, 2 nodos, 3 réplicas, servicio balanceador y reubicación R3'." 
    ], BASE/"arquitectura.png")
    add_content("B. Repositorios y control de versiones", [
        "Repo principal: examen-cng2403-217O02237 (GitHub).",
        "Rama feature/analisis con 3 commits diferenciados; Issue #1; PR #2 con revisión y merge.",
        "main actualizado localmente; historial e integración verificados.",
        "Repo desechable examen-borrado-217O02237: creado, clonado y copia local conservada tras intento de borrado remoto."
    ], BASE/"evidencias/B_git/B_pr_2.png")
    add_content("C. Preparación de datos y reporte", [
        "Limpieza: 26 → 24 filas (1 duplicado por id, 1 visita faltante), sucursales normalizadas, tipos numéricos.",
        "Ingreso previo = unidades_prev × precio.",
        "Indicadores: 661 unidades, $60,605 MXN, 50.0 % demanda alta.",
        "Herramienta cloud sugerida: Google Looker Studio (sin publicar datos ni contratar servicios)."
    ], BASE/"reporte.png")
    add_content("D. Modelo de clasificación", [
        "X = [visitas_prev, unidades_prev, precio]; y = demanda_alta; sin nulos.",
        "Split 75/25 estratificado (18/6), random_state=42; prueba reservada.",
        "CV estratificada 3 pliegues: Árbol de Decisión 0.8889, Random Forest 0.8889.",
        "Selección automática por empate: Árbol de Decisión (primero en lista), entrenado con 18 registros."
    ], BASE/"grafica_demanda_alta.png")
    add_content("Conclusión y entrega", [
        "Portal reproducible en Docker/Nginx, datos limpios con reporte, y modelo didáctico comparado automáticamente.",
        "Todos los archivos en main; sin credenciales.",
        f"Repositorio: {REPO}"
    ])
    out = EVD / "Plantilla_Presentacion_Examen.pptx"
    prs.save(out)
    print(out)


def build_pdf():
    out = BASE / "Evidencias_Examen_CNG2403_217O02237.pdf"
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(name='J', parent=styles['Normal'], alignment=TA_JUSTIFY, fontSize=9, leading=12, spaceAfter=6))
    styles.add(ParagraphStyle(name='Cap', parent=styles['Normal'], alignment=TA_CENTER, fontSize=8, textColor=colors.HexColor('#5E7186'), spaceAfter=10, italic=True))
    styles.add(ParagraphStyle(name='Sec', parent=styles['Heading2'], textColor=colors.HexColor('#0B1F3A'), spaceBefore=8, spaceAfter=8))
    story = []
    story.append(Paragraph("INSTITUTO TECNOLÓGICO SUPERIOR DE XALAPA<br/>Ingeniería en Sistemas Computacionales", ParagraphStyle('C1', parent=styles['Title'], alignment=TA_CENTER, fontSize=14, textColor=colors.HexColor('#0B1F3A'), leading=18)))
    story.append(Spacer(1, 0.3*cm))
    story.append(Paragraph("Examen práctico 3 — Evidencias", ParagraphStyle('C2', parent=styles['Title'], alignment=TA_CENTER, fontSize=24, textColor=colors.HexColor('#0B1F3A'))))
    story.append(Paragraph("Plataforma de análisis comercial", ParagraphStyle('C3', parent=styles['Normal'], alignment=TA_CENTER, fontSize=13, textColor=colors.HexColor('#17B6A7'), spaceAfter=16)))
    data = [["Nombre", ALUMNO],["Matrícula", MATRICULA],["Grupo", GRUPO],["Fecha", FECHA],["Repositorio", REPO]]
    t = Table(data, colWidths=[4*cm, 12*cm])
    t.setStyle(TableStyle([('BACKGROUND',(0,0),(0,-1),colors.HexColor('#F4F7FB')),('FONTNAME',(0,0),(0,-1),'Helvetica-Bold'),('BOX',(0,0),(-1,-1),0.5,colors.HexColor('#DCE5EE')),('INNERGRID',(0,0),(-1,-1),0.5,colors.HexColor('#DCE5EE')),('FONTSIZE',(0,0),(-1,-1),9),('PADDING',(0,0),(-1,-1),6)]))
    story.append(t)
    story.append(PageBreak())

    def img(path, caption, w=16*cm):
        p = Path(path)
        if not p.exists(): return
        im = RLImage(str(p))
        ratio = im.imageHeight / float(im.imageWidth)
        im.drawWidth = min(w, 16*cm)
        im.drawHeight = im.drawWidth * ratio
        if im.drawHeight > 18*cm:
            im.drawHeight = 18*cm
            im.drawWidth = im.drawHeight / ratio
        story.append(im)
        story.append(Paragraph(caption, styles['Cap']))

    sections = [
        ("A. Contenedores y orquestación",
         "Imagen portal-analisis:217O02237 (nginx:alpine). Contenedores portal-8081:8081 y portal-8082:8082 activos (HTTP 200). Se detuvo portal-8082: 8081=200, 8082=DOWN; se reinició y ambos volvieron a 200. Arquitectura propuesta: plano de control, 2 nodos, 3 réplicas, servicio de balanceo; ante falla del nodo 1, R3 se reubica como R3' en nodo 2 con capacidad.",
         [(BASE/"evidencias/A_docker/A_terminal_docker.png","Figura A1. Build, contenedores, detención y recuperación."),
          (BASE/"evidencias/A_docker/A_navegador_ambos_puertos.png","Figura A2. Navegador con puertos 8081 y 8082."),
          (BASE/"arquitectura.png","Figura A3. Esquema de arquitectura en clúster.")]),
        ("B. Repositorios y control de versiones",
         f"Repositorio principal: {REPO}. Commit inicial en main; rama feature/analisis con commits diferenciados; Issue #1; PR #2 revisado, comentado y fusionado. main local actualizada. Repo desechable examen-borrado-217O02237: creado y clonado; la eliminación remota por API devolvió 403 (admin rights) a pesar de scope repo; la copia local se conservó como evidencia.",
         [(BASE/"evidencias/B_git/B_repo_main.png","Figura B1. Repositorio principal en GitHub."),
          (BASE/"evidencias/B_git/B_commits_main.png","Figura B2. Historial de commits."),
          (BASE/"evidencias/B_git/B_issue_1.png","Figura B3. Issue #1."),
          (BASE/"evidencias/B_git/B_pr_2.png","Figura B4. Pull Request #2 integrado.")]),
        ("C. Preparación de datos y reporte",
         "ventas_original.csv conservado. Limpieza: 26 filas originales, 1 duplicado por id eliminado, 1 fila sin visitas_prev eliminada, 24 filas limpias. Sucursales normalizadas (Centro, Norte, Sur) y tipos numéricos verificados. ingreso_previo = unidades_prev × precio. Indicadores: 661 unidades previas, $60,605 MXN ingreso previo total, 50.0 % demanda alta (12/24). Herramienta cloud sugerida: Google Looker Studio.",
         [(BASE/"reporte.png","Figura C1. Reporte con indicadores, gráficas y conclusión."),
          (BASE/"grafica_ingreso_por_sucursal.png","Figura C2. Ingreso previo por sucursal (MXN)."),
          (BASE/"grafica_demanda_alta.png","Figura C3. Observaciones por nivel de demanda.")]),
        ("D. Creación automatizada de un modelo",
         "Datos limpios sin nulos en columnas del modelo. X=[visitas_prev, unidades_prev, precio], y=demanda_alta. Split 75/25 estratificado, random_state=42: entrenamiento 18 (9/9), prueba reservada 6 (3/3). CV estratificada de 3 pliegues sobre entrenamiento: Árbol de Decisión 0.8889, Random Forest 0.8889. Empate: se seleccionó Árbol de Decisión (primero en lista). Entrenado con 18 registros; prueba reservada para evaluación posterior.",
         [(BASE/"evidencias/D_modelo/modelo.png", "Figura D1. Evidencia de notebook/modelo.")])
    ]

    for title, text, imgs in sections:
        story.append(Paragraph(title, styles['Sec']))
        story.append(Paragraph(text, styles['J']))
        for p,c in imgs: img(p,c)
        story.append(PageBreak())

    doc = SimpleDocTemplate(str(out), pagesize=A4, rightMargin=1.5*cm, leftMargin=1.5*cm, topMargin=1.5*cm, bottomMargin=1.5*cm)
    doc.build(story)
    print(out)


if __name__ == '__main__':
    build_word(); build_ppt(); build_pdf()
