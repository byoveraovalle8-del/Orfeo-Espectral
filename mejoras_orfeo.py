"""
ORFEO ESPECTRAL · MÓDULO DE MEJORAS (versión 2 propuesta)
==========================================================

Archivo complementario para app.py. No cambia el comportamiento actual:
cada función se activa desde una llamada pequeña dentro de app.py.

Contenido:
  1. Etiquetas de nivel Básico / Medio / Avanzado para los 10 ejercicios.
  2. Desarrollo analítico paso a paso dentro de cada ejercicio (expander).
  3. Exportación de la solución a LaTeX (.tex) y a PDF (opcional, reportlab).
  4. Página "Orfeo: el mito y las ondas".
  5. Página "Resonancia y FRF": curva |H(omega)| de un 1 GDL.
  6. Página "Glosario y autoevaluación".
  7. Detector corregido de picos para el Ejercicio 9 (evita el falso 1.55 Hz).

Requisitos nuevos opcionales:
  pip install reportlab     # solo para el botón PDF; sin él la app sigue funcionando
"""

import io
import numpy as np

# ---------------------------------------------------------------------------
# 1. Niveles de los ejercicios (misma graduación que el Capítulo III del informe)
# ---------------------------------------------------------------------------
NIVELES = {
    1: "Básico",
    2: "Básico",
    3: "Básico",
    4: "Medio",
    5: "Medio",
    6: "Medio",
    7: "Medio",
    8: "Avanzado",
    9: "Avanzado",
    10: "Avanzado",
}

COLOR_NIVEL = {
    "Básico": "#2E7D32",
    "Medio": "#D4A017",
    "Avanzado": "#B23A48",
}


def banner_nivel(st, numero):
    """Muestra una pastilla de color con el nivel del ejercicio."""
    nivel = NIVELES.get(numero, "")
    color = COLOR_NIVEL.get(nivel, "#0B2545")
    st.markdown(
        f"""
        <span style="display:inline-block;background:{color}18;color:{color};
        border:1px solid {color};border-radius:999px;padding:2px 12px;
        font-size:0.85rem;font-weight:600;margin-bottom:6px;">
        Nivel {nivel} · Ejercicio {numero}
        </span>
        """,
        unsafe_allow_html=True,
    )


# ---------------------------------------------------------------------------
# 2. Desarrollo paso a paso (esquema analítico; los cálculos completos
#    permanecen en el Capítulo III del informe PDF)
# ---------------------------------------------------------------------------
PASOS = {
    1: [
        ("Paso 1 · Identificar la forma general",
         r"La señal es \(x(t)=A\cos(2\pi f t+\varphi)\). Se compara con "
         r"\(x(t)=0{,}04\cos(4\pi t+\pi/3)\)."),
        ("Paso 2 · Extraer parámetros",
         r"\(A=0{,}04\ \mathrm{m}\), \(\omega=4\pi\ \mathrm{rad/s}\), "
         r"\(\varphi=\pi/3\ \mathrm{rad}\)."),
        ("Paso 3 · Calcular frecuencia y período",
         r"De \(\omega=2\pi f\): \(f=4\pi/(2\pi)=2\ \mathrm{Hz}\); "
         r"con \(T=1/f\): \(T=0{,}5\ \mathrm{s}\)."),
        ("Paso 4 · Verificar en la gráfica",
         r"La curva del laboratorio debe completar 2 ciclos por segundo y "
         r"alcanzar un máximo de 4 cm respecto del equilibrio."),
    ],
    2: [
        ("Paso 1 · Explotar la simetría impar",
         r"La onda cuadrada es impar y de valor medio nulo: \(a_0=0\) y "
         r"los coeficientes cosenoidales \(a_n=0\)."),
        ("Paso 2 · Calcular coeficientes senoidales",
         r"\(b_n=\frac{2}{T}\int_{-T/2}^{T/2}x(t)\sin(n\omega_0 t)\,dt\); "
         r"resultan nulos para los armónicos pares."),
        ("Paso 3 · Series truncada",
         r"Onda reconstruida: \(x(t)\approx\frac{4A}{\pi}\sum_{k=0}^{K}"
         r"\frac{\sin((2k+1)\omega_0 t)}{2k+1}\)."),
        ("Paso 4 · Observar el fenómeno de Gibbs",
         r"Al aumentar los armónicos la aproximación mejora; en las "
         r"discontinuidades persiste un sobreimpulso cercano al 9 %."),
    ],
    3: [
        ("Paso 1 · Separar la integral por la parte positiva y negativa",
         r"La función \(e^{-a|t|}\) es par; las partes imaginarias se cancelan."),
        ("Paso 2 · Usar la integral conocida",
         r"\(\int_0^\infty e^{-at}\cos(bt)\,dt=\frac{a}{a^2+b^2}\), "
         r"con \(b=2\pi f\)."),
        ("Paso 3 · Resultado",
         r"\(X(f)=\frac{2a}{a^2+(2\pi f)^2}\); en \(f=0\), "
         r"\(X(0)=2/a\). Para \(a=2\ \mathrm{s}^{-1}\): \(X(0)=1\)."),
        ("Paso 4 · Interpretar",
         r"El espectro es real, par y máximo en frecuencia cero; al crecer "
         r"a la señal decae más rápido y el espectro se ensancha."),
    ],
    4: [
        ("Paso 1 · Aplicar linealidad",
         r"\(\mathcal{F}\{A_1 x(t)+A_2 y(t)\}=A_1 X(f)+A_2 Y(f)\)."),
        ("Paso 2 · Aplicar desplazamiento temporal",
         r"\(\mathcal{F}\{x(t-t_0)\}=X(f)e^{-i2\pi f t_0}\)."),
        ("Paso 3 · Medir el efecto",
         r"El módulo \(|X(f)|\) no cambia; la fase se desplaza en "
         r"\(\Delta\varphi=-2\pi f t_0\)."),
        ("Paso 4 · Verificación numérica",
         r"Con \(t_0=0{,}25\ \mathrm{s}\) y \(f=2\ \mathrm{Hz}\): "
         r"\(\Delta\varphi=-2\pi(2)(0{,}25)=-\pi\ \mathrm{rad}\)."),
    ],
    5: [
        ("Paso 1 · Plantear la definición",
         r"\(X(f)=\int_{-\tau/2}^{\tau/2}A\,e^{-i2\pi f t}\,dt\)."),
        ("Paso 2 · Integrar",
         r"Resultado \(X(f)=A\tau\,\mathrm{sinc}(f\tau)\), con "
         r"\(\mathrm{sinc}(u)=\sin(\pi u)/(\pi u)\)."),
        ("Paso 3 · Valor en origen y ceros",
         r"\(X(0)=A\tau\); los ceros están en \(f=\pm n/\tau\). Para "
         r"\(A=1,\ \tau=0{,}80\ \mathrm{s}\): \(X(0)=0{,}80\) y el primer "
         r"cero en \(\pm1{,}25\ \mathrm{Hz}\)."),
        ("Paso 4 · Principio de incertidumbre",
         r"Un pulso más estrecho en el tiempo produce un espectro más ancho."),
    ],
    6: [
        ("Paso 1 · Escribir la DFT",
         r"\(X[k]=\sum_{n=0}^{N-1}x[n]e^{-i2\pi kn/N}\)."),
        ("Paso 2 · Ubicar el componente",
         r"Para \(N=64,\ f_s=64\ \mathrm{Hz},\ f_0=8\ \mathrm{Hz}\) el bin "
         r"es \(k=f_0 N/f_s=8\)."),
        ("Paso 3 · Coeficientes del coseno",
         r"\(X[8]=N/2=32\) y \(X[56]=N/2=32\); resolución "
         r"\(\Delta f=f_s/N=1\ \mathrm{Hz}\); Nyquist \(f_s/2=32\ \mathrm{Hz}\)."),
        ("Paso 4 · Reconstruir con la inversa",
         r"La transformada inversa recupera la secuencia; el error máximo "
         r"numérico es del orden de \(10^{-14}\) por redondeo."),
    ],
    7: [
        ("Paso 1 · Frecuencia de Nyquist",
         r"\(f_N=f_s/2\). Con \(f_s=20\ \mathrm{Hz}\): \(f_N=10\ \mathrm{Hz}\)."
         r" Como \(f_s=2f_0=14\ \mathrm{Hz}\) requeridos, se cumple el criterio."),
        ("Paso 2 · Resolución frecuencial",
         r"\(\Delta f=1/T_{\mathrm{obs}}=1/2=0{,}50\ \mathrm{Hz}\)."),
        ("Paso 3 · Número de muestras",
         r"\(N=f_s T_{\mathrm{obs}}=20\times2=40\) muestras."),
        ("Paso 4 · Precauciones reales",
         r"En obras se requiere filtro antialias y margen de muestreo; la "
         r"resolución mejora con registros más largos."),
    ],
    8: [
        ("Paso 1 · Construir la señal",
         r"\(x(t)=\sin(2\pi 3t)+0{,}6\sin(2\pi 8t)+0{,}3\sin(2\pi 13t)\)."),
        ("Paso 2 · Parámetros de registro",
         r"\(f_s=200\ \mathrm{Hz},\ T_{\mathrm{obs}}=4\ \mathrm{s},\ N=800\); "
         r"\(\Delta f=f_s/N=0{,}25\ \mathrm{Hz}\)."),
        ("Paso 3 · Calcular la FFT",
         r"\(X[k]=\sum_n x[n]e^{-i2\pi kn/N}\); la FFT es solo un algoritmo "
         r"eficiente para evaluar la DFT."),
        ("Paso 4 · Leer el espectro",
         r"Deben aparecer picos relativos 1,0; 0,6; 0,3 en 3, 8 y 13 Hz. Si "
         r"la duración no contiene ciclos completos aparece fuga espectral."),
    ],
    9: [
        ("Paso 1 · Modelo físico",
         r"Respuesta libre amortiguada de dos modos: "
         r"\(x(t)=e^{-0{,}06t}[0{,}8\sin(2\pi f_1t)+0{,}35\sin(2\pi f_2t)]+\eta(t)\)."),
        ("Paso 2 · Frecuencias nominales",
         r"Modo 1 \(f_1=1{,}50\ \mathrm{Hz}\); modo 2 \(f_2=4{,}20\ \mathrm{Hz}\); "
         r"\(f_s=100\ \mathrm{Hz}\), \(T_{\mathrm{obs}}=20\ \mathrm{s}\), "
         r"\(\Delta f=0{,}05\ \mathrm{Hz}\)."),
        ("Paso 3 · Ventana Hann",
         r"\(w[n]=\sin^2\!\bigl(\pi n/(N-1)\bigr)\) reduce la fuga espectral."),
        ("Paso 4 · Identificación de picos",
         r"Se buscan máximos locales prominentes con separación mínima; se "
         r"comparan contra las frecuencias nominales. La señal es sintética: "
         r"no diagnostica un puente real."),
    ],
    10: [
        ("Paso 1 · Modelo de acelerograma sintético",
         r"\(a(t)=e^{-((t-12)/6)^2}[a_1\sin(2\pi 1{,}2t)+"
         r"a_2\sin(2\pi 4{,}5t)]+\eta(t)\)."),
        ("Paso 2 · Parámetros",
         r"\(a_1=1{,}00,\ a_2=0{,}40,\ f_s=100\ \mathrm{Hz},\ T_{\mathrm{obs}}=30\ \mathrm{s}\), "
         r"\(N=3000\), \(\Delta f\approx0{,}0333\ \mathrm{Hz}\)."),
        ("Paso 3 · Espectro global",
         r"La FFT con ventana Hann resume el contenido frecuencial; el pico "
         r"global de la configuración inicial se sitúa cerca de 1,20 Hz."),
        ("Paso 4 · Límites del método",
         r"El espectro global no indica en qué instante actúa cada componente; "
         r"para evolución temporal se usan STFT u ondículas. No es un acelerograma real."),
    ],
}


def mostrar_pasos(st, numero):
    """Expander con el desarrollo analítico paso a paso del ejercicio."""
    pasos = PASOS.get(numero, [])
    if not pasos:
        return
    with st.expander("🧮 Desarrollo paso a paso (esquema analítico)", expanded=False):
        for titulo, contenido in pasos:
            st.markdown(f"**{titulo}**")
            contenido_md = contenido.replace(r"\(", "$").replace(r"\)", "$")
            st.markdown(contenido_md)
        st.caption("Desarrollo algebraico completo: Capítulo III del informe.")


# ---------------------------------------------------------------------------
# 3. Exportación: LaTeX (.tex) y PDF (opcional con reportlab)
# ---------------------------------------------------------------------------
def _plantilla_tex(titulo, entradas, formulas, notas=""):
    lineas_entrada = "\n".join(
        f"  {k} & {v} \\\\" for k, v in entradas.items()
    )
    cuerpo_formulas = "\n\n".join(formulas)
    partes = [
        "% Solucion generada por Orfeo Espectral (compilable con LaTeX)\n",
        r"\documentclass[11pt]{article}" + "\n",
        r"\usepackage[spanish]{babel}" + "\n",
        r"\usepackage[utf8]{inputenc}" + "\n",
        r"\usepackage{amsmath}" + "\n",
        r"\usepackage{geometry}" + "\n",
        r"\geometry{margin=2.5cm}" + "\n",
        r"\title{" + titulo + "}" + "\n",
        r"\author{Orfeo Espectral - Laboratorio de Fourier}" + "\n",
        r"\date{}" + "\n",
        r"\begin{document}" + "\n",
        r"\maketitle" + "\n",
        r"\section*{Parametros de la configuracion}" + "\n",
        r"\begin{tabular}{ll}" + "\n",
        lineas_entrada + "\n",
        r"\end{tabular}" + "\n\n",
        r"\section*{Desarrollo}" + "\n",
        cuerpo_formulas + "\n\n",
    ]
    if notas:
        partes += [r"\section*{Notas}" + "\n", notas + "\n"]
    partes.append(r"\end{document}" + "\n")
    return "".join(partes)


def descargar_solucion_tex(st, numero, titulo, entradas, formulas,
                           notas="", key_prefix="tex"):
    """Botón de descarga de la solución en código LaTeX (.tex)."""
    texto = _plantilla_tex(titulo, entradas, formulas, notas)
    st.download_button(
        f"Descargar solución (.tex)",
        texto.encode("utf-8"),
        file_name=f"orfeo_ejercicio_{numero:02d}.tex",
        mime="text/plain",
        key=f"{key_prefix}_tex_ej{numero}",
    )


def descargar_solucion_pdf(st, numero, titulo, entradas, formulas_texto,
                           figura_bytes=None, key_prefix="pdf"):
    """Botón opcional de solución en PDF (requiere: pip install reportlab)."""
    try:
        from reportlab.lib.pagesizes import A4
        from reportlab.lib.styles import getSampleStyleSheet
        from reportlab.platypus import (
            SimpleDocTemplate, Paragraph, Spacer, Image, Table, TableStyle,
        )
        from reportlab.lib import colors
    except ImportError:
        st.caption("Instala `reportlab` (pip install reportlab) para habilitar la exportación PDF.")
        return

    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4,
                            leftMargin=50, rightMargin=50,
                            topMargin=50, bottomMargin=50)
    estilos = getSampleStyleSheet()
    historia = [Paragraph(titulo, estilos["Title"]), Spacer(1, 10)]
    datos_tabla = [["Parámetro", "Valor"]] + [[k, str(v)] for k, v in entradas.items()]
    tabla = Table(datos_tabla, hAlign="LEFT")
    tabla.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0B2545")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#9FB8CC")),
    ]))
    historia += [tabla, Spacer(1, 12)]
    for formula in formulas_texto:
        historia += [Paragraph(formula, estilos["BodyText"]), Spacer(1, 6)]
    if figura_bytes is not None:
        datos_fig = (figura_bytes.getvalue()
                     if hasattr(figura_bytes, "getvalue") else figura_bytes)
        historia += [Spacer(1, 10),
                     Image(io.BytesIO(datos_fig), width=440, height=260)]
    doc.build(historia)
    buffer.seek(0)
    st.download_button(
        f"Descargar solución (.pdf)",
        buffer.getvalue(),
        file_name=f"orfeo_ejercicio_{numero:02d}.pdf",
        mime="application/pdf",
        key=f"{key_prefix}_pdf_ej{numero}",
    )


# ---------------------------------------------------------------------------
# 4. Página dedicada a Orfeo
# ---------------------------------------------------------------------------
def pagina_orfeo(st, NAVY, GOLD, CYAN, figura_a_bytes):
    import matplotlib.pyplot as plt
    st.header("Orfeo: el mito, la lira y las ondas")
    col_texto, col_fig = st.columns([1.1, 1.0])
    with col_texto:
        st.markdown(
            """
            En la mitología griega, **Orfeo** era el cantor más famoso: con la
            música de su lira calmaba animales, conmovía árboles y detenía
            corrientes de agua. Su instrumento vibraba por **cuerdas tensadas**;
            cada cuerda produce un tono fundamental y, al mismo tiempo,
            **armónicos** de frecuencias múltiples de ese tono.

            Esa imagen es exactamente la metáfora del análisis de Fourier:
            toda señal compleja —un temblor de tierra, la vibración de un
            puente, una onda sonora— puede escucharse como la suma de
            vibraciones puras (senos y cosenos), del mismo modo que una nota
            de lira es la suma de sus armónicos.

            Donde Orfeo escuchaba **armonía**, la transformada de Fourier
            revela **espectro**: la lista de frecuencias, amplitudes y fases
            que componen una señal. La Ingeniería Civil hereda esa herramienta
            para estudiar vibraciones de edificios, puentes y registros
            sísmicos con el mismo espíritu de escuchar las componentes
            ocultas dentro de un movimiento observado.
            """
        )
        st.latex(
            r"x(t)=a_0+\sum_{n=1}^{\infty}"
            r"\bigl[a_n\cos(n\omega_0 t)+b_n\sin(n\omega_0 t)\bigr]"
        )
        st.info(
            "La lira de Orfeo y la serie de Fourier comparten una idea central: "
            "lo complejo se explica como suma de vibraciones elementales."
        )
    with col_fig:
        f0 = 2.0
        t = np.linspace(0, 1.0, 2000)
        h1 = np.sin(2 * np.pi * f0 * t)
        h2 = 0.5 * np.sin(2 * np.pi * 2 * f0 * t)
        h3 = 0.33 * np.sin(2 * np.pi * 3 * f0 * t)
        suma = h1 + h2 + h3
        fig, ax = plt.subplots(figsize=(7, 4.2))
        ax.plot(t, h1, color=CYAN, lw=1.3, label=f"1er armónico {f0:.0f} Hz")
        ax.plot(t, h2, color=GOLD, lw=1.3, label=f"2do armónico {2*f0:.0f} Hz")
        ax.plot(t, h3, color=NAVY, lw=1.3, label=f"3er armónico {3*f0:.0f} Hz")
        ax.plot(t, suma, color="black", lw=1.8, label="Suma (nota de lira)")
        ax.set_xlabel("Tiempo (s)")
        ax.set_ylabel("Amplitud")
        ax.set_title("Armónicos de una cuerda y su suma")
        ax.grid(alpha=0.25)
        ax.legend(fontsize=8)
        imagen = figura_a_bytes(fig)
        st.pyplot(fig)
        st.download_button(
            "Descargar figura (PNG)", imagen,
            file_name="orfeo_armonicos_lira.png", mime="image/png",
            key="dl_orfeo_lira",
        )
        plt.close(fig)


# ---------------------------------------------------------------------------
# 5. Página de resonancia: curva de respuesta en frecuencia |H(omega)|
# ---------------------------------------------------------------------------
def pagina_frf(st, NAVY, GOLD, CYAN, figura_a_bytes):
    import matplotlib.pyplot as plt
    st.header("Resonancia y función de respuesta en frecuencia (FRF)")
    st.markdown(
        r"Para un sistema de un grado de libertad amortiguado, la magnitud de "
        r"la FRF respecto de la frecuencia natural es"
    )
    st.latex(
        r"\left|H(r)\right|=\frac{1}{\sqrt{(1-r^2)^2+(2\zeta r)^2}}, "
        r"\qquad r=\frac{\omega}{\omega_n}"
    )
    c1, c2 = st.columns(2)
    wn = c1.slider("Frecuencia natural ωn (rad/s)", 1.0, 30.0, 8.0, 0.5,
                   key="frf_wn")
    zeta = c2.slider("Razón de amortiguamiento ζ", 0.01, 0.30, 0.05, 0.01,
                     key="frf_zeta")
    r = np.linspace(0.0, 2.0, 1200)
    h = 1.0 / np.sqrt((1.0 - r ** 2) ** 2 + (2.0 * zeta * r) ** 2)
    r_pico = np.sqrt(max(0.0, 1.0 - 2.0 * zeta ** 2))
    h_pico = 1.0 / (2.0 * zeta * np.sqrt(max(1e-9, 1.0 - zeta ** 2)))
    m1, m2 = st.columns(2)
    m1.metric("Frecuencia de resonancia (r = ω/ωn)", f"{r_pico:.4f}")
    m2.metric("Magnitud máxima |H|máx", f"{h_pico:.3f}")
    fig, ax = plt.subplots(figsize=(9, 4.5))
    ax.plot(r, h, color=NAVY, lw=2, label=r"|H(r)|")
    ax.axvline(r_pico, color=GOLD, ls="--", lw=1.2, label="Pico de resonancia")
    ax.plot(r_pico, h_pico, "o", color=GOLD)
    ax.set_xlabel(r"r = ω / ωn")
    ax.set_ylabel("|H(ω)| (adimensional)")
    ax.set_title("Curva de respuesta en frecuencia de un 1 GDL amortiguado")
    ax.grid(alpha=0.25)
    ax.legend()
    imagen = figura_a_bytes(fig)
    st.pyplot(fig)
    st.download_button(
        "Descargar curva FRF (PNG)", imagen,
        file_name="frf_resonancia.png", mime="image/png", key="dl_frf",
    )
    plt.close(fig)
    st.info(
        "A menor amortiguamiento, el pico es más alto y estrecho: la estructura "
        "resuena con más fuerza cerca de ωn. En diseño civil se evita que las "
        "frecuencias de cargas (tráfico, viento, sismo) coincidan con ωn."
    )


# ---------------------------------------------------------------------------
# 6. Glosario y autoevaluación
# ---------------------------------------------------------------------------
GLOSARIO = [
    ("Amplitud", "Valor máximo de la oscilación respecto del equilibrio."),
    ("Frecuencia f (Hz)", "Número de ciclos por segundo; f = ω/(2π)."),
    ("Fase φ", "Desplazamiento temporal de la senoide respecto del origen."),
    ("Serie de Fourier", "Descomposición de una señal periódica en armónicos senoidales."),
    ("Transformada de Fourier", "Transforma la señal del dominio del tiempo al dominio de la frecuencia."),
    ("DFT", "Transformada discreta de Fourier: operación sobre una secuencia finita de N muestras."),
    ("FFT", "Familia de algoritmos eficientes para calcular la DFT; no es una transformada distinta."),
    ("Nyquist (fs/2)", "Frecuencia máxima que puede representarse sin aliasing; se requiere fs ≥ 2fmax."),
    ("Aliasing (plegamiento)", "Distorsión que aparece cuando el muestreo es demasiado lento."),
    ("Resolución frecuencial Δf", "Separación mínima entre dos picos distinguibles; Δf = 1/Tobs."),
    ("Fuga espectral (leakage)", "Dispersión de energía hacia bins vecinos por ventaneo y finitud del registro."),
    ("Ventana Hann", "Ponderación suavizada del registro que reduce la fuga espectral."),
    ("Armónico", "Componente de frecuencia n·f0 (múltiplo entero de la fundamental)."),
    ("FRF (respuesta en frecuencia)", "Función H(ω): relación entre excitación y respuesta de un sistema."),
    ("Amortiguamiento ζ", "Disipación de energía; reduce la altura del pico de resonancia."),
    ("Espectro de respuesta sísmica", "Gráfica de máximo respuesta elástica vs. período; no es igual al espectro de Fourier."),
]

CUESTIONES = [
    {
        "pregunta": "1. ¿Qué relación existe entre la FFT y la DFT?",
        "opciones": [
            "Son dos transformadas matemáticas distintas.",
            "La FFT es un algoritmo eficiente para calcular la DFT.",
            "La FFT solo sirve para señales continuas.",
        ],
        "correcta": 1,
        "explicacion": "La DFT es la operación; la FFT es el algoritmo rápido que la evalúa.",
    },
    {
        "pregunta": "2. El criterio de Nyquist exige que:",
        "opciones": [
            "fs ≥ 2·fmax",
            "fs ≤ fmax",
            "fs = fmax/2",
        ],
        "correcta": 0,
        "explicacion": "La frecuencia de muestreo debe superar el doble de la frecuencia máxima de la señal.",
    },
    {
        "pregunta": "3. Un pulso muy estrecho en el tiempo produce un espectro:",
        "opciones": [
            "Muy angosto alrededor de cero.",
            "Más ancho en frecuencia.",
            "Imposible de calcular.",
        ],
        "correcta": 1,
        "explicacion": "Es el principio de incertidumbre tiempo-frecuencia: anchura temporal ↔ anchura espectral.",
    },
    {
        "pregunta": "4. La resolución Δf de un registro de duración Tobs es:",
        "opciones": ["Δf = Tobs", "Δf = 1/Tobs", "Δf = fs·Tobs"],
        "correcta": 1,
        "explicacion": "Registros más largos mejoran la resolución frecuencial.",
    },
    {
        "pregunta": "5. En el Ejercicio 9, las frecuencias modales sintéticas de referencia son:",
        "opciones": ["1.50 Hz y 4.20 Hz", "1.50 Hz y 1.55 Hz", "100 Hz y 50 Hz"],
        "correcta": 0,
        "explicacion": "1.50 y 4.20 Hz son los modos introducidos; 1.55 Hz corresponde a un bin vecino por fuga, no a un modo.",
    },
    {
        "pregunta": "6. En un sistema de un GDL, al aumentar ζ el pico de resonancia:",
        "opciones": ["Sube y se estrecha", "Baja y se aplana", "No cambia"],
        "correcta": 1,
        "explicacion": "El amortiguamiento disipa energía y reduce la amplificación en resonancia.",
    },
    {
        "pregunta": "7. Una señal sísmica sintética del laboratorio debe interpretarse como:",
        "opciones": [
            "Un acelerograma real de un sismo.",
            "Una simulación didáctica, no un diagnóstico estructural.",
            "Un certificado de seguridad de la estructura.",
        ],
        "correcta": 1,
        "explicacion": "Los ejercicios 9 y 10 son señales artificiales con fines de aprendizaje.",
    },
]


def pagina_glosario_quiz(st):
    st.header("Glosario y autoevaluación")
    with st.expander("📖 Glosario mínimo de Fourier e Ingeniería Civil", expanded=True):
        lineas = ["| Término | Definición |", "|---|---|"]
        for termino, definicion in GLOSARIO:
            definicion = definicion.replace("|", "/")
            lineas.append(f"| **{termino}** | {definicion} |")
        st.markdown("\n".join(lineas))

    st.subheader("Autoevaluación (7 preguntas)")
    if "quiz_respuestas" not in st.session_state:
        st.session_state.quiz_respuestas = {}
    for i, q in enumerate(CUESTIONES):
        st.markdown(f"**{q['pregunta']}**")
        st.session_state.quiz_respuestas[i] = st.radio(
            "Selecciona tu respuesta:",
            q["opciones"],
            key=f"quiz_p{i}",
            index=None,
        )
    if st.button("Calificar autoevaluación", key="quiz_calificar"):
        aciertos = 0
        for i, q in enumerate(CUESTIONES):
            eleccion = st.session_state.quiz_respuestas.get(i)
            if eleccion is None:
                st.warning(f"Pregunta {i+1}: sin responder.")
                continue
            if q["opciones"].index(eleccion) == q["correcta"]:
                aciertos += 1
                st.success(f"Pregunta {i+1}: correcta. {q['explicacion']}")
            else:
                st.error(f"Pregunta {i+1}: incorrecta. {q['explicacion']}")
        st.metric("Resultado", f"{aciertos} de {len(CUESTIONES)} aciertos")


# ---------------------------------------------------------------------------
# 7. Detector corregido de picos (Ejercicio 9) — reemplaza la lógica
#    "top-2 bins", que confundía fuga del modo 1 con el modo 2.
# ---------------------------------------------------------------------------
def detectar_picos_modos(freq, amp, fmin=0.0, fmax=12.0,
                          separacion_hz=0.30, umbral_rel=0.12):
    """Detecta máximos locales prominentes del espectro.

    Parámetros
    ----------
    freq, amp : arrays unidimensionales del espectro (rFFT).
    separacion_hz : distancia mínima entre picos aceptados.
    umbral_rel : altura mínima como fracción del máximo de la banda.

    Devuelve lista ordenada por frecuencia de tuplas (frecuencia, amplitud).
    """
    mascara = (freq > fmin) & (freq < fmax)
    f = np.asarray(freq)[mascara]
    a = np.asarray(amp)[mascara]
    if len(a) < 5:
        return []
    paso = float(np.median(np.diff(f)))
    orden = max(1, int(round(separacion_hz / max(paso, 1e-9))))
    candidatos = []
    for i in range(1, len(a) - 1):
        es_maximo = a[i] >= a[i - 1] and a[i] >= a[i + 1]
        if es_maximo and a[i] >= umbral_rel * a.max():
            candidatos.append((float(a[i]), float(f[i])))
    candidatos.sort(reverse=True)
    elegidos = []
    for amplitud, frecuencia in candidatos:
        if all(abs(frecuencia - f_elegida) >= separacion_hz
               for _, f_elegida in elegidos):
            elegidos.append((amplitud, frecuencia))
    elegidos.sort(key=lambda par: par[1])
    return [(frecuencia, amplitud) for amplitud, frecuencia in elegidos]
