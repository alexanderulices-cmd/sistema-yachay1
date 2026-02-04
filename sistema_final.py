import streamlit as st
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.utils import simpleSplit
import qrcode
import os
from datetime import datetime
import io

# --- 1. CONFIGURACIÓN INICIAL ---
st.set_page_config(page_title="YACHAY DIGITAL PRO", page_icon="🎓", layout="wide")

# --- 2. GESTIÓN DE ESTADO ---
def init_state():
    keys = ['alumno', 'dni', 'grado', 'apoderado', 'dni_apo', 'autenticado']
    for k in keys:
        if k not in st.session_state:
            st.session_state[k] = "" if k != 'autenticado' else False

def limpiar_datos():
    st.session_state.alumno = ""
    st.session_state.dni = ""
    st.session_state.grado = ""
    st.session_state.apoderado = ""
    st.session_state.dni_apo = ""
    # Limpiamos también las notas de conducta si existen en el estado
    for i in range(1, 6):
        if f"cond_anio_{i}" in st.session_state: st.session_state[f"cond_anio_{i}"] = ""
        if f"cond_nota_{i}" in st.session_state: st.session_state[f"cond_nota_{i}"] = ""

init_state()

# --- 3. LOGIN ---
def verificar_login():
    if not st.session_state.autenticado:
        col1, col2, col3 = st.columns([1,2,1])
        with col2:
            st.title("🔐 Sistema Oficial Yachay")
            st.markdown("Ingrese sus credenciales de acceso.")
            password = st.text_input("Contraseña:", type="password")
            if st.button("Ingresar al Sistema"):
                if password == "yachay2026":
                    st.session_state.autenticado = True
                    st.rerun()
                else:
                    st.error("Acceso Denegado")
        st.stop()

verificar_login()

# --- 4. FUNCIONES DE AYUDA ---
def obtener_fecha_espanol(anio_doc):
    meses = {
        1: "Enero", 2: "Febrero", 3: "Marzo", 4: "Abril", 5: "Mayo", 6: "Junio",
        7: "Julio", 8: "Agosto", 9: "Septiembre", 10: "Octubre", 11: "Noviembre", 12: "Diciembre"
    }
    hoy = datetime.now()
    return f"Chinchero, {hoy.day} de {meses[hoy.month]} del {anio_doc}"

def poner_fondo(c, width, height):
    if os.path.exists("fondo.png"):
        try:
            c.drawImage("fondo.png", 0, 0, width=width, height=height)
        except:
            pass

def escribir_parrafo(c, texto, x, y, ancho_max, fuente, tamano, interlineado=14):
    """Escribe texto multilínea y devuelve la nueva posición Y"""
    lines = simpleSplit(texto, fuente, tamano, ancho_max)
    for line in lines:
        c.setFont(fuente, tamano)
        c.drawString(x, y, line)
        y -= interlineado
    return y

# --- 5. GENERADOR DE PDF ---
def generar_pdf(tipo_doc, datos, config):
    buffer = io.BytesIO()
    c = canvas.Canvas(buffer, pagesize=A4)
    width, height = A4
    
    # Variables de configuración
    frase_anio = config['frase']
    y_frase = config['y_frase'] 
    y_titulo = config['y_titulo']
    anio_doc = config['anio']
    directora = config['directora']
    promotor = config['promotor']
    qr_x = config['qr_x']
    qr_y = config['qr_y']

    # --- PÁGINA 1 ---
    poner_fondo(c, width, height)
    
    # ENCABEZADO: FRASE DEL AÑO (Ocultar en Carta Compromiso si falta espacio, pero aquí entra bien)
    if tipo_doc != "CARTA COMPROMISO PADRE DE FAMILIA":
        c.setFont("Helvetica-Oblique", 8)
        c.drawCentredString(width/2, y_frase, f'"{frase_anio}"')

    # FECHA
    c.setFont("Helvetica", 11)
    c.drawRightString(width - 60, y_frase - 20, obtener_fecha_espanol(anio_doc))

    # TÍTULO DEL DOCUMENTO
    c.setFont("Helvetica-Bold", 16)
    c.drawCentredString(width/2, y_titulo, tipo_doc)
    c.line(100, y_titulo-3, width-100, y_titulo-3) 

    # CUERPO DEL DOCUMENTO
    y = y_titulo - 45
    margen_x = 60
    ancho_texto = width - 120

    # LÓGICA DE TEXTOS
    if tipo_doc == "CONSTANCIA DE VACANTE":
        y = escribir_parrafo(c, "LA DIRECCIÓN DE LA INSTITUCIÓN EDUCATIVA PARTICULAR ALTERNATIVO YACHAY DE CHINCHERO, SUSCRIBE LA PRESENTE CONSTANCIA:", margen_x, y, ancho_texto, "Helvetica", 11)
        y -= 20
        c.setFont("Helvetica-Bold", 11)
        c.drawString(margen_x, y, "HACE CONSTAR:")
        y -= 20
        texto_cuerpo = f"Que, existe vacante disponible en el NIVEL {datos['grado'].upper()} - Para el/la alumno(a) {datos['alumno'].upper()} CON DNI {datos['dni']}. Para el año escolar {anio_doc}."
        y = escribir_parrafo(c, texto_cuerpo, margen_x, y, ancho_texto, "Helvetica", 11)
        y -= 15
        y = escribir_parrafo(c, "Por lo que se debe consignar los siguientes documentos:", margen_x, y, ancho_texto, "Helvetica", 11)
        y -= 15
        requisitos = ["• Certificado de Estudios original.", "• Resolución de traslado.", "• Libreta de SIAGIE.", "• Ficha única de matrícula de SIAGIE.", "• DNI (FOTOCOPIAS) del alumno y de los padres.", "• SIS O ESSALUD (Fotocopia).", "• Constancia de no Deudor.", "• Una mica para los documentos."]
        for req in requisitos:
            c.drawString(margen_x + 20, y, req)
            y -= 15
        y -= 20
        c.drawString(margen_x, y, "Se le expide el presente documento a solicitud del Padre/Madre:")
        y -= 15
        c.setFont("Helvetica-Bold", 11)
        c.drawCentredString(width/2, y, f"{datos['apoderado'].upper()} CON DNI {datos['dni_apo']}")

    elif tipo_doc == "CONSTANCIA DE NO DEUDOR":
        y -= 20
        y = escribir_parrafo(c, "LA DIRECCIÓN DE LA INSTITUCIÓN EDUCATIVA ALTERNATIVO YACHAY DE CHINCHERO.", margen_x, y, ancho_texto, "Helvetica", 12)
        y -= 30
        c.setFont("Helvetica-Bold", 12)
        c.drawString(margen_x, y, "HACE CONSTAR:")
        y -= 30
        texto = f"Que el (la) estudiante: {datos['alumno'].upper()} CON DNI {datos['dni']}. No presenta ninguna deuda ni por matrícula ni por mensualidades a lo largo de sus estudios en nuestra Institución."
        y = escribir_parrafo(c, texto, margen_x, y, ancho_texto, "Helvetica", 12, 16)
        y -= 40
        y = escribir_parrafo(c, "Se expide la presente constancia a petición escrita del apoderado para los fines que viera por conveniente.", margen_x, y, ancho_texto, "Helvetica", 12)

    elif tipo_doc == "CONSTANCIA DE ESTUDIOS":
        y -= 20
        y = escribir_parrafo(c, "LA DIRECCIÓN DE LA INSTITUCIÓN EDUCATIVA PARTICULAR ALTERNATIVO YACHAY DE CHINCHERO, SUSCRIBE LA PRESENTE CONSTANCIA DE ESTUDIOS:", margen_x, y, ancho_texto, "Helvetica", 12)
        y -= 30
        c.setFont("Helvetica-Bold", 12)
        c.drawString(margen_x, y, "HACE CONSTAR:")
        y -= 20
        texto = f"Que, la alumna(o), {datos['alumno'].upper()} CON DNI {datos['dni']}. Se encuentra matriculado en esta institución para este año escolar {anio_doc} en el NIVEL {datos['grado'].upper()}."
        y = escribir_parrafo(c, texto, margen_x, y, ancho_texto, "Helvetica", 12, 16)
        y -= 20
        texto2 = f"Demostrando puntualidad y responsabilidad en sus actividades escolares. Se le expide el presente documento a solicitud del Apoderado {datos['apoderado'].upper()} DNI {datos['dni_apo']}."
        y = escribir_parrafo(c, texto2, margen_x, y, ancho_texto, "Helvetica", 12, 16)

    elif tipo_doc == "CONSTANCIA DE CONDUCTA":
        # Lógica actualizada para tabla dinámica
        y -= 20
        texto = f"Que, {datos['alumno'].upper()} CON DNI {datos['dni']}, ha cursado estudios en nuestra institución obteniendo las siguientes calificaciones en conducta:"
        y = escribir_parrafo(c, texto, margen_x, y, ancho_texto, "Helvetica", 11, 14)
        y -= 30
        
        # CABECERA DE TABLA
        tabla_x = width/2 - 120
        c.setFont("Helvetica-Bold", 10)
        c.drawString(tabla_x, y, "GRADO")
        c.drawString(tabla_x + 100, y, "AÑO")
        c.drawString(tabla_x + 200, y, "NOTA")
        y -= 5
        c.line(tabla_x-10, y, tabla_x + 250, y)
        y -= 20
        
        # CONTENIDO DINÁMICO
        grados_nombres = ["PRIMERO", "SEGUNDO", "TERCERO", "CUARTO", "QUINTO"]
        c.setFont("Helvetica", 10)
        
        tiene_datos = False
        for i in range(5):
            anio_val = datos['conducta'][i]['anio']
            nota_val = datos['conducta'][i]['nota']
            
            # Solo imprimimos si hay año o nota
            if anio_val or nota_val:
                tiene_datos = True
                c.drawString(tabla_x, y, grados_nombres[i])
                c.drawString(tabla_x + 100, y, anio_val)
                c.drawString(tabla_x + 200, y, nota_val)
                y -= 18
        
        if not tiene_datos:
            c.drawString(tabla_x, y, "-- Sin información registrada --")
            y -= 20

        y -= 30
        y = escribir_parrafo(c, "Se le expide el presente documento a solicitud del interesado para los fines que viera por conveniencia.", margen_x, y, ancho_texto, "Helvetica", 11)

    elif tipo_doc == "CONSTANCIA DE TRABAJO":
        y -= 20
        c.setFont("Helvetica-Bold", 12)
        c.drawString(margen_x, y, "HACE CONSTAR:")
        y -= 30
        # Sin apoderado, texto directo
        texto = f"Que, la Profesora/Profesor: {datos['alumno'].upper()} CON DNI {datos['dni']}, con domicilio legal en Cusco. Ha desarrollado su Trabajo como Docente de aula en el nivel {datos['grado'].upper()}, durante el año escolar {anio_doc-1} en la INSTITUCIÓN EDUCATIVA ALTERNATIVO YACHAY."
        y = escribir_parrafo(c, texto, margen_x, y, ancho_texto, "Helvetica", 12, 18)
        y -= 20
        c.drawString(margen_x, y, "Demostrando puntualidad, liderazgo y responsabilidad.")
        y -= 30
        c.drawString(margen_x, y, "Se le expide la presente constancia a solicitud del interesado.")

    elif tipo_doc == "CARTA COMPROMISO PADRE DE FAMILIA":
        # AUMENTO DE TAMAÑO (Fuente 10 -> 10.5 y mayor interlineado)
        c.setFont("Helvetica", 10.5)
        texto_intro = f"Por medio del presente Yo {datos['apoderado'].upper()} identificado con DNI N° {datos['dni_apo']}, padre o madre de familia de mi menor hijo(a), llamado(a) {datos['alumno'].upper()}."
        y = escribir_parrafo(c, texto_intro, margen_x, y, ancho_texto, "Helvetica", 10.5, 14)
        y -= 12
        texto_consciente = "Consciente de las normas y disposiciones de la Dirección del Colegio y la importancia que tiene para la formación de los aprendizajes... Me comprometo a cumplir las siguientes disposiciones:"
        y = escribir_parrafo(c, texto_consciente, margen_x, y, ancho_texto, "Helvetica", 10.5, 14)
        y -= 18
        
        puntos = [
            "1. Cuidaré que mi hijo(a) asista al colegio puntualmente.",
            "2. Cuidaré que cumpla diariamente con sus tareas escolares.",
            "3. Enviaré a mi hijo(a) bien aseado y con el uniforme correcto.",
            "4. Exigiré permanentemente que sea respetuoso (saludar, agradecer).",
            "5. Colaboraré en las necesidades que el docente requiera en aula.",
            "6. Trataré bien y sin violencia física/verbal a mi hijo(a).",
            "7. Atenderé los problemas de conducta manteniendo comunicación con el docente.",
            "8. Me responsabilizaré de los daños que ocasione mi hijo(a).",
            "9. Vigilaré que no use vocabulario inadecuado o agresiones.",
            "10. Acudiré a la escuela ante cualquier llamado del docente o Director.",
            "11. Asistiré puntualmente a las reuniones de padres de familia.",
            "12. Justificaré oportunamente las inasistencias (30% inasistencia = retiro).",
            "13. Pagaré oportunamente cada fin de mes la pensión de enseñanza.",
            "14. Me comprometo a no interferir en actividades pedagógicas."
        ]
        
        # Loop con un poco más de aire
        for p in puntos:
            y = escribir_parrafo(c, p, margen_x, y, ancho_texto, "Helvetica", 10, 13)
        
        y -= 15
        y = escribir_parrafo(c, "Confíe en su colegio y asegure la buena formación de su hijo(a). La mejor herencia es la educación.", margen_x, y, ancho_texto, "Helvetica-Oblique", 10)

        # DOBLE FIRMA (Posición fija abajo)
        y = 90 
        c.line(80, y, 220, y)
        c.line(240, y, 380, y)
        c.line(400, y, 540, y)
        y -= 15
        c.setFont("Helvetica", 7)
        c.drawCentredString(150, y, "FIRMA PADRE/MADRE")
        
        c.drawCentredString(310, y, directora.upper())
        c.drawCentredString(310, y-10, "DIRECTORA") # CORREGIDO: SOLO DIRECTORA
        
        c.drawCentredString(470, y, promotor.upper())
        c.drawCentredString(470, y-10, "PROMOTOR")
        
        c.save()
        buffer.seek(0)
        return buffer

    # FIRMA Y QR (Para documentos normales)
    if tipo_doc != "CARTA COMPROMISO PADRE DE FAMILIA":
        y_firma = 140
        c.line(200, y_firma, 395, y_firma)
        c.setFont("Helvetica-Bold", 10)
        c.drawCentredString(width/2, y_firma - 15, directora.upper())
        c.setFont("Helvetica", 9)
        c.drawCentredString(width/2, y_firma - 28, "DIRECTORA") # CORREGIDO: SOLO DIRECTORA

        # QR DE VALIDACIÓN
        qr_data = f"YACHAY OFICIAL|{tipo_doc}|{datos['dni']}|{anio_doc}"
        qr = qrcode.make(qr_data)
        qr.save("temp_qr.png")
        
        c.drawImage("temp_qr.png", qr_x, qr_y, width=70, height=70)
        c.setFont("Helvetica", 6)
        c.drawCentredString(qr_x + 35, qr_y - 5, "DOCUMENTO DIGITAL VÁLIDO")

    c.save()
    buffer.seek(0)
    return buffer

# --- 6. INTERFAZ GRÁFICA ---

# SIDEBAR
with st.sidebar:
    st.header("⚙️ Configuración")
    anio_sel = st.number_input("Año del Documento", 2024, 2030, 2026)
    
    st.markdown("---")
    st.subheader("📏 Calibración de Impresión")
    
    # VALORES POR DEFECTO ACTUALIZADOS SEGÚN TU CAPTURA
    with st.expander("📝 Texto y Títulos"):
        y_frase_sel = st.slider("Altura Frase del Año:", 600, 800, 700) 
        y_titulo_sel = st.slider("Altura Título Documento:", 500, 750, 631) # Valor exacto de tu captura
        frase_defecto = "AÑO DE LA ESPERANZA Y EL FORTALECIMIENTO DE LA DEMOCRACIA"
        frase_sel = st.text_area("Frase del Año:", frase_defecto)

    with st.expander("🔳 Posición Código QR"):
        qr_x_sel = st.slider("Mover Derecha/Izquierda (X):", 0, 500, 435) # Valor de tu captura
        qr_y_sel = st.slider("Mover Arriba/Abajo (Y):", 0, 200, 47)       # Valor de tu captura

    st.markdown("---")
    st.caption("Firmas:")
    directora_sel = st.text_input("Directora:", "Prof. Ana María CUSI INCA")
    promotor_sel = st.text_input("Promotor:", "Prof. Leandro CORDOVA TOCRE")

# AREA PRINCIPAL
col_izq, col_der = st.columns(2)

with col_izq:
    st.markdown("### 👤 Datos del Beneficiario")
    tipo_seleccionado = st.selectbox("Seleccione Documento:", [
        "CONSTANCIA DE VACANTE", "CONSTANCIA DE NO DEUDOR", 
        "CONSTANCIA DE ESTUDIOS", "CONSTANCIA DE CONDUCTA",
        "CONSTANCIA DE TRABAJO", "CARTA COMPROMISO PADRE DE FAMILIA"
    ])
    
    lbl_alumno = "Nombre del Docente:" if tipo_seleccionado == "CONSTANCIA DE TRABAJO" else "Nombre del Alumno:"
    alumno = st.text_input(lbl_alumno, key="alumno")
    dni = st.text_input("DNI:", key="dni")
    
    lbl_grado = "Nivel/Grado que enseña:" if tipo_seleccionado == "CONSTANCIA DE TRABAJO" else "Grado / Nivel actual:"
    if tipo_seleccionado != "CONSTANCIA DE CONDUCTA":
        grado = st.text_input(lbl_grado, key="grado")
    else:
        grado = "Secundaria" # Valor dummy para que no falle lógica

with col_der:
    # OCULTAR APODERADO SI ES CONSTANCIA DE TRABAJO
    if tipo_seleccionado != "CONSTANCIA DE TRABAJO":
        st.markdown("### 👨‍👩‍👦 Datos del Apoderado")
        apoderado = st.text_input("Nombre Apoderado:", key="apoderado")
        dni_apo = st.text_input("DNI Apoderado:", key="dni_apo")
    else:
        # Variables vacías para que no de error
        apoderado = ""
        dni_apo = ""

# --- SECCIÓN ESPECIAL PARA CONDUCTA (DINÁMICA) ---
lista_conducta = []
if tipo_seleccionado == "CONSTANCIA DE CONDUCTA":
    st.info("📝 Ingrese los Años y Notas por grado (Deje en blanco si no aplica):")
    cols_cond = st.columns(5)
    grados_txt = ["1° Año", "2° Año", "3° Año", "4° Año", "5° Año"]
    
    for i in range(5):
        with cols_cond[i]:
            st.markdown(f"**{grados_txt[i]}**")
            a = st.text_input(f"Año", key=f"cond_anio_{i+1}")
            n = st.text_input(f"Nota", key=f"cond_nota_{i+1}")
            lista_conducta.append({"anio": a, "nota": n})
else:
    # Rellenar con vacíos para evitar error
    for i in range(5): lista_conducta.append({"anio": "", "nota": ""})


st.markdown("---")

# BOTONES DE ACCIÓN
col_btn1, col_btn2 = st.columns([2, 1])

with col_btn1:
    if st.button("🖨️ GENERAR DOCUMENTO OFICIAL", type="primary", use_container_width=True):
        if alumno and dni:
            datos = {
                "alumno": alumno, "dni": dni, "grado": grado if 'grado' in locals() else "",
                "apoderado": apoderado, "dni_apo": dni_apo,
                "conducta": lista_conducta
            }
            config = {
                "frase": frase_sel, "anio": anio_sel,
                "y_frase": y_frase_sel, "y_titulo": y_titulo_sel,
                "directora": directora_sel, "promotor": promotor_sel,
                "qr_x": qr_x_sel, "qr_y": qr_y_sel
            }
            
            pdf_buffer = generar_pdf(tipo_seleccionado, datos, config)
            
            st.success(f"✅ {tipo_seleccionado} generado exitosamente.")
            st.download_button(
                label="⬇️ DESCARGAR PDF AHORA",
                data=pdf_buffer,
                file_name=f"{tipo_seleccionado}_{dni}.pdf",
                mime="application/pdf"
            )
        else:
            st.warning("⚠️ Por favor completa al menos Nombre y DNI.")

with col_btn2:
    if st.button("🔄 NUEVO / LIMPIAR", on_click=limpiar_datos, use_container_width=True):
        st.rerun()

st.markdown("---")
st.caption("Sistema de Gestión Documental YACHAY v4.0 Final")