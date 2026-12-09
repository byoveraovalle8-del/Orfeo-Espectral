"""
ORFEO ESPECTRAL - Laboratorio de análisis de Fourier para Ingeniería Civil
Interfaz principal construida con Streamlit.

Ejecutar desde la raíz del proyecto:
    streamlit run app.py

Notas de estabilidad (revisión de navegación):
- Todos los controles interactivos tienen una `key` explícita y prefijada por
  página/ejercicio para que React de Streamlit nunca reutilice nodos entre
  ejercicios distintos.
- El enrutado usa el número de ejercicio parseado de la etiqueta exacta; con
  `startswith("Ejercicio 1")` la opción "Ejercicio 10" entraba en la rama 1.
- Las figuras de Matplotlib se cierran después de mostrarlas para evitar
  acumulación de manejadores y renders obsoletos al cambiar de página.
- Al cambiar de página se limpian las claves de estado de la página anterior.
"""

import os
import sys
import io
import ast
import csv

# Garantiza que la raíz del proyecto esté en el camino de importación
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import streamlit as st

try:
    import pandas as pd
except ImportError:  # pragma: no cover - solo si falta la dependencia
    pd = None

# Estilo unificado de las figuras: paleta navy / cian / dorado
plt.rcParams.update({
    "font.size": 11,
    "axes.titlesize": 12,
    "axes.titleweight": "bold",
    "axes.labelsize": 11,
    "axes.edgecolor": "#0B2545",
    "axes.labelcolor": "#0B2545",
    "xtick.color": "#0B2545",
    "ytick.color": "#0B2545",
    "grid.color": "#C9D9E8",
    "grid.alpha": 0.6,
    "figure.facecolor": "white",
    "axes.facecolor": "white",
    "legend.framealpha": 0.92,
    "legend.fontsize": 9.5,
})

from senales import vector_tiempo, cosenoidal, caracteristicas_coseno
from fourier import (
    onda_cuadrada,
    serie_fourier_cuadrada,
    armonicos_impares,
    espectro_fft,
)
from muestreo import frecuencia_nyquist, frecuencia_alias
from aplicaciones_civiles import vibra_libre_amortiguada
from ejercicio_01 import construir as construir_ejercicio_01
from ejercicio_02 import construir as construir_ejercicio_02
from ejercicios_03_10 import render_ejercicio

# === MEJORA V2: módulo de niveles, pasos, exportación y páginas nuevas ===
import mejoras_orfeo as mo

# ---------------------------------------------------------------------------
# Identidad visual: azul marino, dorado, blanco, cian
# ---------------------------------------------------------------------------
NAVY = "#0B2545"
NAVY2 = "#13315C"
GOLD = "#D4A017"
CYAN = "#48CAE4"
WHITE = "#FFFFFF"

st.set_page_config(page_title="Orfeo Espectral", page_icon="📈", layout="wide")

st.markdown(
    f"""
    <style>
    .stApp {{ background: #F6FAFD; }}
    header[data-testid="stHeader"] {{ background: {NAVY}; }}
    section[data-testid="stSidebar"] {{ background: {NAVY2}; }}
    section[data-testid="stSidebar"] * {{ color: #EAF6FF !important; }}
    h1, h2, h3, h4 {{ color: {NAVY} !important; }}
    .orfeo-hero {{
        background: linear-gradient(135deg, {NAVY} 0%, {NAVY2} 55%, #1B4F72 100%);
        padding: 28px 32px; border-radius: 16px; color: {WHITE};
        border-left: 8px solid {GOLD}; margin-bottom: 18px;
    }}
    .orfeo-hero h1 {{ color: {WHITE} !important; letter-spacing: 2px; }}
    .orfeo-sub {{ color: {CYAN} !important; font-size: 1.05rem; }}
    .card {{
        background: {WHITE}; border: 1px solid #D9E6F2;
        border-top: 4px solid {GOLD}; border-radius: 12px;
        padding: 14px 16px; margin: 8px 0;
    }}
    .card h4 {{ margin-bottom: 6px; }}
    .tag {{
        display: inline-block; background: {CYAN}22; color: {NAVY};
        border: 1px solid {CYAN}; border-radius: 999px;
        padding: 2px 10px; margin: 2px; font-size: 0.82rem;
    }}
    /* Títulos de sección con barra dorada */
    div[data-testid="stMain"] h2 {{
        border-left: 5px solid {GOLD}; padding-left: 12px;
    }}
    /* Etiquetas de controles y valores de deslizadores */
    .stSlider label, div[data-testid="stSlider"] label {{
        color: {NAVY} !important; font-weight: 600;
    }}
    /* Bloques de ecuaciones: tarjeta clara con borde dorado */
    .katex-container, .katex-display {{
        background: #F2F8FC; border: 1px solid #D9E6F2;
        border-left: 4px solid {GOLD}; border-radius: 10px;
        padding: 10px 18px; margin: 10px 0; overflow-x: auto;
    }}
    /* Botones de descarga con identidad dorada/cian */
    .stDownloadButton > button, div.stButton > button {{
        background: linear-gradient(135deg, #EAF6FF 0%, #D8F3FB 100%);
        color: {NAVY}; border: 1px solid {GOLD}; border-radius: 10px;
        font-weight: 600; padding: 0.45rem 1rem;
    }}
    .stDownloadButton > button:hover, div.stButton > button:hover {{
        border-color: {CYAN}; color: {NAVY};
    }}
    /* Tarjetas de métricas con borde cian superior */
    div[data-testid="stMetric"] {{
        background: #FFFFFF; border: 1px solid #D9E6F2;
        border-top: 3px solid {CYAN}; border-radius: 10px; padding: 8px 12px;
    }}
    </style>
    """,
    unsafe_allow_html=True,
)


# ---------------------------------------------------------------------------
# Utilidades
# ---------------------------------------------------------------------------
def figura_a_bytes(fig, dpi=300):
    """Convierte una figura de Matplotlib a bytes PNG para descarga."""
    buffer = io.BytesIO()
    fig.savefig(buffer, format="png", dpi=dpi, bbox_inches="tight")
    buffer.seek(0)
    return buffer


def cerrar_figura(fig):
    """Libera el manejador de Matplotlib tras mostrar la figura.

    Evita que las figuras se acumulen en el registro global del backend Agg
    mientras el usuario navega entre ejercicios.
    """
    if fig is not None:
        plt.close(fig)


def serie_a_csv_bytes(t, x):
    """Serializa una serie (tiempo, amplitud) a bytes CSV sin dependencias."""
    buffer = io.StringIO()
    escritor = csv.writer(buffer)
    escritor.writerow(["tiempo_s", "senal"])
    for ti, xi in zip(t, x):
        escritor.writerow([f"{ti:.10g}", f"{xi:.10g}"])
    return buffer.getvalue().encode("utf-8")


def evaluar_expresion_segura(expresion, t):
    """Evalúa una función de t con un AST restringido (sin eval libre).

    Permite números, la variable t, constantes pi y e, operaciones
    aritméticas y funciones matemáticas de un argumento.
    """
    expresion = (expresion or "").strip()
    if not expresion:
        raise ValueError("Escribe una expresión para x(t); por ejemplo sin(2*pi*5*t).")
    arbol = ast.parse(expresion, mode="eval")
    funciones = {
        "sin": np.sin, "cos": np.cos, "tan": np.tan,
        "exp": np.exp, "sqrt": np.sqrt, "abs": np.abs,
        "log": np.log,
    }
    constantes = {"pi": np.pi, "e": np.e}
    binops = {
        ast.Add: lambda a, b: a + b,
        ast.Sub: lambda a, b: a - b,
        ast.Mult: lambda a, b: a * b,
        ast.Div: lambda a, b: a / b,
        ast.Pow: lambda a, b: a ** b,
    }
    unops = {ast.UAdd: lambda a: a, ast.USub: lambda a: -a}

    def recorrer(nodo):
        if isinstance(nodo, ast.Constant) and isinstance(nodo.value, (int, float)):
            return nodo.value
        if isinstance(nodo, ast.Name):
            if nodo.id == "t":
                return t
            if nodo.id in constantes:
                return constantes[nodo.id]
            raise ValueError(f"Variable no permitida: {nodo.id}. Utiliza únicamente t.")
        if isinstance(nodo, ast.BinOp) and type(nodo.op) in binops:
            return binops[type(nodo.op)](recorrer(nodo.left), recorrer(nodo.right))
        if isinstance(nodo, ast.UnaryOp) and type(nodo.op) in unops:
            return unops[type(nodo.op)](recorrer(nodo.operand))
        if isinstance(nodo, ast.Call) and isinstance(nodo.func, ast.Name):
            nombre = nodo.func.id
            if nombre not in funciones or len(nodo.args) != 1:
                raise ValueError("Función no permitida o número incorrecto de argumentos.")
            return funciones[nombre](recorrer(nodo.args[0]))
        raise ValueError(
            "Expresión no válida. Usa t, números, +, -, *, /, ** y "
            "sin, cos, tan, exp, sqrt, abs o log."
        )

    resultado = np.asarray(recorrer(arbol.body), dtype=float)
    if resultado.ndim == 0:
        resultado = np.full_like(t, float(resultado), dtype=float)
    if resultado.shape != t.shape or not np.all(np.isfinite(resultado)):
        raise ValueError("La expresión produjo valores no finitos o incompatibles con t.")
    return resultado


def numero_ejercicio(etiqueta):
    """Extrae el número entero de una etiqueta 'Ejercicio N · ...'; None si no lo es."""
    if not etiqueta.startswith("Ejercicio "):
        return None
    parte = etiqueta.split("·")[0].replace("Ejercicio", "").strip()
    return int(parte) if parte.isdigit() else None


# Claves de estado de cada página. Al cambiar de página se eliminan las de la
# página anterior para que no reaparezcan valores ni selecciones obsoletas.
CLAVES_PAGINA = {
    "Señales sinusoidales": ["sin_amp", "sin_f", "sin_phi"],
    "Serie de Fourier": ["fourier_n"],
    "DFT y FFT": ["dft_f1", "dft_f2", "dft_dur"],
    "Muestreo y Nyquist": ["nyq_f", "nyq_fs"],
    "Aplicaciones civiles": ["cv_wn", "cv_zeta", "cv_a0"],
    "Laboratorio libre": [
        "lab_modo", "lab_expr", "lab_t0", "lab_tf", "lab_n",
        "lab_csv", "lab_col_t", "lab_col_x",
    ],
}


def limpiar_estado_pagina(pagina):
    """Elimina del session_state las claves pertenecientes a la página saliente."""
    if not pagina:
        return
    numero = numero_ejercicio(pagina)
    if numero is not None:
        prefijo = f"ex{numero}_"
        for clave in list(st.session_state.keys()):
            if clave.startswith(prefijo):
                st.session_state.pop(clave, None)
    for clave in CLAVES_PAGINA.get(pagina, []):
        st.session_state.pop(clave, None)


# ---------------------------------------------------------------------------
# Navegación lateral
# ---------------------------------------------------------------------------
st.sidebar.title("ORFEO ESPECTRAL")
st.sidebar.caption("Laboratorio de Fourier · Ingeniería Civil")

MENU = [
    "Inicio",
    "Señales sinusoidales",
    "Serie de Fourier",
    "Transformada de Fourier",
    "DFT y FFT",
    "Muestreo y Nyquist",
    "Aplicaciones civiles",
    # === MEJORA V2 ===
    "Orfeo: el mito y las ondas",
    "Resonancia y FRF (1 GDL)",
    # === FIN MEJORA V2 ===
    "Ejercicio 1 · Señal sinusoidal",
    "Ejercicio 2 · Serie de Fourier",
    "Ejercicio 3 · Transformada exponencial",
    "Ejercicio 4 · Linealidad y desplazamiento",
    "Ejercicio 5 · Pulso rectangular",
    "Ejercicio 6 · DFT",
    "Ejercicio 7 · Muestreo y resolución",
    "Ejercicio 8 · FFT multicomponente",
    "Ejercicio 9 · Vibración de puente",
    "Ejercicio 10 · Señal sísmica",
    "Laboratorio libre",
    # === MEJORA V2 ===
    "Glosario y autoevaluación",
    # === FIN MEJORA V2 ===
    "Resultados y exportación",
]

menu = st.sidebar.radio("Navegación", MENU, key="menu_principal")

# Limpieza de estado al cambiar de página: la página nueva se dibuja con sus
# valores por defecto en la misma ejecución y los nodos se reconstruyen.
pagina_anterior = st.session_state.get("pagina_anterior")
if pagina_anterior != menu:
    limpiar_estado_pagina(pagina_anterior)
    st.session_state.pagina_anterior = menu

st.sidebar.markdown("---")
st.sidebar.markdown("**Laboratorio:** 10 ejercicios + análisis de señales propias.")
st.sidebar.caption("Python · NumPy · Matplotlib · Streamlit")

# ---------------------------------------------------------------------------
# Páginas
# ---------------------------------------------------------------------------
numero = numero_ejercicio(menu)

if menu == "Inicio":
    st.markdown(
        """
        <div class="orfeo-hero">
          <h1>ORFEO ESPECTRAL</h1>
          <div class="orfeo-sub">Laboratorio computacional de análisis de Fourier · Ingeniería Civil</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.write(
        "**Propósito:** generar, descomponer, reconstruir y analizar señales "
        "periódicas, sísmicas y de vibración estructural mediante herramientas "
        "reproducibles de Python."
    )

    tarjetas = [
        ("1 · Interfaz gráfica", "Menús, botones, parámetros y visualización interactiva."),
        ("2 · Motor matemático", "Series de Fourier, transformadas, DFT y FFT."),
        ("3 · Motor gráfico", "Señales, espectros y comparaciones superpuestas."),
        ("4 · Aplicaciones civiles", "Vibración de puentes, edificios y señales sísmicas."),
        ("5 · Exportación", "Gráficas PNG, soluciones .tex / .pdf y datos CSV del Laboratorio libre."),
        ("Capítulo III", "Diez ejercicios del laboratorio integrados por módulo."),
    ]
    columnas = st.columns(3)
    for columna, (titulo, descripcion) in zip(columnas * 2, tarjetas):
        with columna:
            st.markdown(
                f"<div class='card'><h4>{titulo}</h4>{descripcion}</div>",
                unsafe_allow_html=True,
            )

    st.markdown("**Stack tecnológico**")
    st.markdown(
        '<span class="tag">Python</span><span class="tag">NumPy</span>'
        '<span class="tag">Matplotlib</span><span class="tag">Streamlit</span>'
        '<span class="tag">Pandas</span><span class="tag">ReportLab</span>',
        unsafe_allow_html=True,
    )

elif menu == "Señales sinusoidales":
    st.header("Señal cosenoidal: parámetros e identificación")
    c1, c2, c3 = st.columns(3)
    amplitud = c1.number_input(
        "Amplitud A (m)", 0.001, 1.0, 0.04, step=0.01, key="sin_amp"
    )
    frecuencia = c2.number_input(
        "Frecuencia f (Hz)", 0.1, 20.0, 2.0, step=0.1, key="sin_f"
    )
    fase_grados = c3.slider(
        "Fase inicial φ (grados)", 0, 360, 60, key="sin_phi"
    )
    fase = np.radians(fase_grados)

    datos = caracteristicas_coseno(amplitud, frecuencia, fase)
    t = vector_tiempo(0.0, 2.0, 1000)
    x = cosenoidal(amplitud, frecuencia, fase, t)

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Amplitud (m)", f"{datos['amplitud']:.4f}")
    m2.metric("ω (rad/s)", f"{datos['frecuencia_angular_rad_s']:.4f}")
    m3.metric("Periodo (s)", f"{datos['periodo_s']:.4f}")
    m4.metric("Fase φ", f"{datos['fase_grados']:.2f}°")

    st.latex(r"x(t)=A\cos(2\pi f t+\varphi),\ \omega=2\pi f,\ T=\frac{1}{f}")

    fig, ax = plt.subplots(figsize=(10, 5))
    ax.plot(t, x, color=NAVY, linewidth=2, label="x(t)")
    ax.axhline(0, color=GOLD, linewidth=0.8)
    ax.set_xlabel("Tiempo (s)")
    ax.set_ylabel("Desplazamiento (m)")
    ax.set_title("Señal cosenoidal")
    ax.grid(True, alpha=0.3)
    ax.legend()
    imagen = figura_a_bytes(fig)
    st.pyplot(fig)
    st.download_button(
        "Descargar gráfica (PNG)",
        imagen,
        file_name="senal_cosenoidal.png",
        mime="image/png",
        key="dl_senal_coseno",
    )
    cerrar_figura(fig)

elif menu == "Serie de Fourier":
    st.header("Reconstrucción de una onda cuadrada")
    n_armonicos = st.slider(
        "Número de armónicos impares", 1, 31, 15, key="fourier_n"
    )
    A, T = 1.0, 2.0
    t = np.linspace(-2.0, 2.0, 2000)
    original = onda_cuadrada(t, A, T)

    fig, ax = plt.subplots(figsize=(11, 5.5))
    ax.plot(t, original, color="black", linewidth=2, label="Onda cuadrada original")
    for n in (1, 3, 5, 15):
        ax.plot(t, serie_fourier_cuadrada(t, A, T, n), label=f"{n} armónico(s)")
    ax.plot(
        t,
        serie_fourier_cuadrada(t, A, T, n_armonicos),
        color=CYAN,
        linewidth=2.4,
        linestyle="--",
        label=f"Selección: {n_armonicos}",
    )
    ax.set_xlabel("Tiempo (s)")
    ax.set_ylabel("Amplitud")
    ax.grid(True, alpha=0.3)
    ax.legend()
    imagen = figura_a_bytes(fig)
    st.pyplot(fig)
    st.download_button(
        "Descargar gráfica (PNG)",
        imagen,
        file_name="serie_fourier_onda_cuadrada.png",
        mime="image/png",
        key="dl_serie_fourier",
    )
    cerrar_figura(fig)
    st.latex(
        r"x(t)=\frac{4A}{\pi}\sum_{n=0}^{\infty}"
        r"\frac{\sin\bigl((2n+1)\omega_0 t\bigr)}{2n+1}"
    )
    st.info(
        "**Fenómeno de Gibbs:** en los saltos bruscos aparece un sobreimpulso "
        "cercano al 9% que no desaparece aunque se agreguen más armónicos."
    )
    st.markdown(
        "**Armónicos impares incluidos hasta la selección:** "
        + ", ".join(str(k) for k in armonicos_impares(n_armonicos))
    )

elif menu == "Transformada de Fourier":
    st.header("Transformada de Fourier: propiedades y pares típicos")
    st.markdown(
        r"La transformada relaciona el dominio temporal \(x(t)\) con el dominio "
        r"espectral \(X(f)\). Los ejercicios 3 a 5 de la barra lateral "
        "implementan numéricamente los casos básicos de este panel."
    )
    c1, c2 = st.columns(2)
    with c1:
        st.markdown("**Definición (análisis y síntesis)**")
        st.latex(r"X(f)=\int_{-\infty}^{\infty}x(t)\,e^{-i2\pi f t}\,dt")
        st.latex(r"x(t)=\int_{-\infty}^{\infty}X(f)\,e^{i2\pi f t}\,df")
        st.markdown("**Linealidad**")
        st.latex(r"\mathcal{F}\{A_1 x(t)+A_2 y(t)\}=A_1 X(f)+A_2 Y(f)")
        st.markdown("**Desplazamiento temporal**")
        st.latex(r"\mathcal{F}\{x(t-t_0)\}=X(f)\,e^{-i2\pi f t_0}")
    with c2:
        st.markdown("**Desplazamiento en frecuencia (modulación)**")
        st.latex(r"\mathcal{F}\{x(t)\cos(2\pi f_0 t)\}"
                 r"=\tfrac{1}{2}\big[X(f-f_0)+X(f+f_0)\big]")
        st.markdown("**Escalamiento temporal**")
        st.latex(r"\mathcal{F}\{x(a t)\}=\frac{1}{|a|}\,X\!\left(\frac{f}{a}\right)")
        st.markdown("**Convolución en tiempo → producto en frecuencia**")
        st.latex(r"\mathcal{F}\{(x*y)(t)\}=X(f)\,Y(f)")
    st.markdown("**Pares típicos usados en los ejercicios**")
    st.latex(r"e^{-a|t|}\;\longleftrightarrow\;\frac{2a}{a^2+(2\pi f)^2}")
    st.latex(r"A\,\mathrm{rect}(t/\tau)\;\longleftrightarrow\;A\tau\,\mathrm{sinc}(f\tau)")
    st.info(
        "Los ejercicios 3, 4 y 5 permiten variar los parámetros y observar "
        "en vivo el efecto sobre el módulo y la fase del espectro."
    )

elif menu == "DFT y FFT":
    st.header("Espectro FFT de una señal compuesta")
    c1, c2, c3 = st.columns(3)
    f1 = c1.number_input(
        "Frecuencia 1 (Hz)", 1.0, 50.0, 2.0, key="dft_f1"
    )
    f2 = c2.number_input(
        "Frecuencia 2 (Hz)", 1.0, 50.0, 5.0, key="dft_f2"
    )
    duracion = c3.number_input(
        "Duración (s)", 1.0, 10.0, 4.0, key="dft_dur"
    )
    frecuencia_muestreo = 100.0

    n = int(duracion * frecuencia_muestreo)
    tt = np.linspace(0.0, duracion, n, endpoint=False)
    señal = np.sin(2 * np.pi * f1 * tt) + 0.5 * np.sin(2 * np.pi * f2 * tt)

    freqs, magnitudes = espectro_fft(señal, frecuencia_muestreo)
    fig, ax = plt.subplots(figsize=(10, 4.5))
    ax.plot(freqs, magnitudes, color=NAVY, linewidth=1.8)
    ax.set_xlabel("Frecuencia (Hz)")
    ax.set_ylabel("|X(f)| normalizada")
    ax.set_title("Espectro de magnitud (FFT)")
    ax.grid(True, alpha=0.3)
    st.pyplot(fig)
    cerrar_figura(fig)

    indices = np.argsort(magnitudes)[-2:]
    picos = sorted(round(float(freqs[i]), 2) for i in indices)
    st.markdown(
        "**Picos dominantes detectados (Hz):** "
        + ", ".join(str(p) for p in picos)
    )

elif menu == "Muestreo y Nyquist":
    st.header("Teorema de Nyquist y aliasing")
    f_senal = st.slider(
        "Frecuencia de la señal (Hz)", 1, 20, 3, key="nyq_f"
    )
    fs = st.slider(
        "Frecuencia de muestreo fs (Hz)", 2, 40, 10, key="nyq_fs"
    )

    col1, col2 = st.columns(2)
    col1.metric("Nyquist mínimo (Hz)", f"{frecuencia_nyquist(f_senal):.1f}")
    col2.metric("Frecuencia aparente tras muestreo (Hz)", f"{frecuencia_alias(f_senal, fs):.2f}")

    if fs < frecuencia_nyquist(f_senal):
        st.warning("Aliasing: fs es menor que 2·f. La señal se representa con una frecuencia falsa.")
    else:
        st.success("Muestreo correcto: fs ≥ 2·f (cumple el teorema de Nyquist).")

    tt = np.linspace(0.0, 1.0, 1000)
    x = np.sin(2 * np.pi * f_senal * tt)
    n_muestras = int(1.0 * fs)
    tm = np.linspace(0.0, 1.0, n_muestras, endpoint=False)
    xm = np.sin(2 * np.pi * f_senal * tm)

    fig, ax = plt.subplots(figsize=(10, 4.5))
    ax.plot(tt, x, alpha=0.5, label="Señal continua")
    ml, sl, bl = ax.stem(tm, xm, basefmt=" ", label="Muestras")
    plt.setp(ml, color=GOLD)
    plt.setp(sl, color=GOLD)
    ax.set_xlabel("Tiempo (s)")
    ax.set_ylabel("Amplitud")
    ax.grid(True, alpha=0.3)
    ax.legend()
    st.pyplot(fig)
    cerrar_figura(fig)

elif menu == "Aplicaciones civiles":
    st.header("Vibración libre de un sistema estructural (1 GDL)")
    c1, c2, c3 = st.columns(3)
    wn = c1.slider(
        "Frecuencia natural ωn (rad/s)", 1.0, 30.0, 8.0, key="cv_wn"
    )
    zeta = c2.slider(
        "Razón de amortiguamiento ζ", 0.0, 0.30, 0.05, 0.01, key="cv_zeta"
    )
    a0 = c3.number_input(
        "Desplazamiento inicial (m)", 0.01, 2.0, 1.0, key="cv_a0"
    )

    wd = wn * np.sqrt(max(0.0, 1.0 - zeta ** 2))
    st.metric("Frecuencia amortiguada ωd (rad/s)", f"{wd:.3f}")

    tt = np.linspace(0.0, 6.0, 1000)
    x = vibra_libre_amortiguada(tt, a0, wn, zeta)
    envolvente = a0 * np.exp(-zeta * wn * tt)

    fig, ax = plt.subplots(figsize=(10, 4.5))
    ax.plot(tt, x, color=NAVY, linewidth=2, label="x(t)")
    ax.plot(tt, envolvente, linestyle="--", color=GOLD, label="Envolvente")
    ax.plot(tt, -envolvente, linestyle="--", color=GOLD)
    ax.set_xlabel("Tiempo (s)")
    ax.set_ylabel("Desplazamiento (m)")
    ax.grid(True, alpha=0.3)
    ax.legend()
    st.pyplot(fig)
    cerrar_figura(fig)
    st.latex(r"x(t)=A_0\,e^{-\zeta\omega_n t}\cos(\omega_d t),\ \omega_d=\omega_n\sqrt{1-\zeta^2}")

elif menu == "Laboratorio libre":
    st.header("Laboratorio libre · Análisis de señales propias")
    st.markdown(
        r"Escribe una función de \(t\) o importa un archivo CSV con mediciones "
        r"propias. El programa representa la señal en el tiempo y calcula su "
        "espectro de amplitud mediante FFT."
    )
    modo = st.radio(
        "Origen de los datos",
        ["Escribir función matemática", "Importar archivo CSV"],
        horizontal=True,
        key="lab_modo",
    )

    t = None
    x = None
    fs = None
    valido = False

    if modo == "Escribir función matemática":
        st.markdown(r"**Expresión de \(x(t)\)**")
        expresion = st.text_input(
            "Función en términos de t",
            value="3*sin(2*pi*5*t) + 2*cos(2*pi*8*t)",
            help="Usa t, números, +, -, *, /, ** y sin, cos, tan, exp, sqrt, abs, log, pi. "
                 "Ejemplo: 3*sin(2*pi*5*t) + 2*cos(2*pi*8*t).",
            key="lab_expr",
        )
        c1, c2, c3 = st.columns(3)
        t_inicio = c1.number_input(
            "Tiempo inicial (s)", value=0.0, step=0.5, key="lab_t0"
        )
        t_final = c2.number_input(
            "Tiempo final (s)", min_value=0.1, value=2.0, step=0.5, key="lab_tf"
        )
        n_muestras = c3.number_input(
            "Número de muestras",
            min_value=64, max_value=20000, value=2048, step=256,
            key="lab_n",
        )
        if t_final <= t_inicio:
            st.error("El tiempo final debe ser mayor que el inicial.")
        elif not (expresion or "").strip():
            st.info("Escribe la expresión de x(t) en el campo superior.")
        else:
            n_muestras = max(64, int(n_muestras))
            t = np.linspace(t_inicio, t_final, n_muestras, endpoint=False)
            try:
                x = evaluar_expresion_segura(expresion, t)
                fs = 1.0 / (t[1] - t[0])
                valido = True
            except Exception as exc:
                st.error(f"No se pudo evaluar la función: {exc}")
    else:
        if pd is None:
            st.error("La lectura de CSV requiere pandas; instala las dependencias del requirements.txt.")
        else:
            archivo = st.file_uploader(
                "Carga un archivo CSV", type=["csv"], key="lab_csv"
            )
            if archivo is not None:
                try:
                    df = pd.read_csv(archivo)
                    if len(df.columns) < 2 or len(df) < 4:
                        st.error("El CSV debe contener al menos dos columnas y cuatro filas.")
                    else:
                        st.dataframe(df.head())
                        cc1, cc2 = st.columns(2)
                        col_t = cc1.selectbox(
                            "Columna de tiempo (s)", list(df.columns),
                            index=0, key="lab_col_t",
                        )
                        opciones_x = [c for c in df.columns if c != col_t]
                        if not opciones_x:
                            st.error("No hay una segunda columna disponible para la señal.")
                        else:
                            col_x = cc2.selectbox(
                                "Columna de señal", opciones_x, key="lab_col_x"
                            )
                            t = pd.to_numeric(df[col_t], errors="coerce").to_numpy(dtype=float)
                            x = pd.to_numeric(df[col_x], errors="coerce").to_numpy(dtype=float)
                            mascara = np.isfinite(t) & np.isfinite(x)
                            t, x = t[mascara], x[mascara]
                            if len(t) < 4 or np.any(np.diff(t) <= 0):
                                st.error("La columna de tiempo debe tener al menos cuatro valores crecientes.")
                            else:
                                dt = float(np.mean(np.diff(t)))
                                irregularidad = float(np.max(np.abs(np.diff(t) - dt)) / dt)
                                if irregularidad > 0.01:
                                    st.error("El muestreo no es uniforme: esta FFT directa requiere espaciamiento constante.")
                                else:
                                    fs = 1.0 / dt
                                    valido = True
                except Exception as exc:
                    st.error(f"No se pudo leer el CSV: {exc}")

    if valido and t is not None and x is not None:
        if len(x) < 4:
            st.error("Se requieren al menos cuatro muestras.")
        else:
            x_centrada = x - np.mean(x)
            freqs = np.fft.rfftfreq(len(x), d=1.0 / fs)
            espectro = np.abs(np.fft.rfft(x_centrada)) * 2.0 / len(x)
            espectro[0] = espectro[0] / 2.0
            if len(x) % 2 == 0:
                espectro[-1] = espectro[-1] / 2.0
            resolucion = fs / len(x)

            cuerpo = espectro[1:]
            k = min(5, len(cuerpo))
            idx = np.argsort(cuerpo)[-k:] + 1
            idx = idx[np.argsort(espectro[idx])[::-1]]

            m1, m2, m3 = st.columns(3)
            m1.metric("Muestras", f"{len(x):,}")
            m2.metric("Frecuencia de muestreo", f"{fs:.4g} Hz")
            m3.metric("Resolución frecuencial Δf", f"{resolucion:.4g} Hz")
            st.latex(r"X[k]=\sum_{n=0}^{N-1}x[n]\,e^{-i2\pi kn/N}")

            fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10, 7))
            ax1.plot(t, x, color=NAVY, linewidth=1.5)
            ax1.set_title("Señal en el dominio del tiempo")
            ax1.set_xlabel("Tiempo (s)")
            ax1.set_ylabel("Amplitud")
            ax2.plot(freqs, espectro, color=CYAN, linewidth=1.8)
            ax2.fill_between(freqs, espectro, color=CYAN, alpha=0.12)
            for i in idx:
                ax2.plot(freqs[i], espectro[i], "o", color=GOLD, ms=6)
            ax2.set_title("Espectro de amplitud (FFT)")
            ax2.set_xlabel("Frecuencia (Hz)")
            ax2.set_ylabel("Amplitud")
            ax2.set_xlim(left=0)
            for ax in (ax1, ax2):
                ax.grid(alpha=0.25)
            fig.tight_layout()
            imagen = figura_a_bytes(fig)
            st.pyplot(fig)

            st.subheader("Frecuencias dominantes")
            filas = [
                {
                    "Frecuencia (Hz)": round(float(freqs[i]), 4),
                    "Amplitud espectral": round(float(espectro[i]), 6),
                }
                for i in idx
            ]
            st.dataframe(filas, hide_index=True)

            st.download_button(
                "Descargar gráfica PNG",
                imagen,
                file_name="orfeo_laboratorio_libre.png",
                mime="image/png",
                key="dl_lab_png",
            )
            st.download_button(
                "Descargar datos procesados CSV",
                serie_a_csv_bytes(t, x),
                file_name="orfeo_senal_analizada.csv",
                mime="text/csv",
                key="dl_lab_csv",
            )
            cerrar_figura(fig)
            st.caption(
                "El espectro se calcula con FFT y asume muestreo uniforme. "
                "Con datos reales verifica unidades, calibración y frecuencia de muestreo."
            )

elif numero == 1:
    st.header("Ejercicio 1 · Identificación de una señal sinusoidal")
    datos, fig = construir_ejercicio_01()
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Amplitud (m)", f"{datos['amplitud']:.4f}")
    m2.metric("Frecuencia (Hz)", f"{datos['frecuencia_hz']:.2f}")
    m3.metric("ω (rad/s)", f"{datos['frecuencia_angular_rad_s']:.4f}")
    m4.metric("Periodo (s)", f"{datos['periodo_s']:.4f}")
    st.write(f"Fase inicial: {datos['fase_rad']:.4f} rad = {datos['fase_grados']:.2f}°")
    imagen = figura_a_bytes(fig)
    st.pyplot(fig)
    st.download_button(
        "Descargar PNG (300 dpi)",
        imagen,
        file_name="ejercicio_01_senal_sinusoidal.png",
        mime="image/png",
        key="dl_ex1",
    )
    # === MEJORA V2: exportación de la solución ===
    mo.descargar_solucion_tex(
        st, 1, "Ejercicio 1 · Identificación de una señal sinusoidal",
        {"Amplitud A (m)": "0.04", "Frecuencia f (Hz)": "2.00",
         "Fase φ": "60° (π/3 rad)", "Periodo T (s)": "0.50"},
        [r"$x(t)=A\cos(2\pi f t+\varphi),\quad \omega=2\pi f,\quad T=1/f$"],
        notas="Señal idealizada de demostración; no es una medición experimental.",
    )
    mo.descargar_solucion_pdf(
        st, 1, "Ejercicio 1 · Identificación de una señal sinusoidal",
        {"Amplitud A (m)": "0.04", "Frecuencia f (Hz)": "2.00",
         "Fase φ": "60° (π/3 rad)", "Periodo T (s)": "0.50"},
        ["x(t) = A cos(2π f t + φ); ω = 2π f; T = 1/f.",
         "Desarrollo algebraico completo en el Capítulo III del informe."],
        figura_bytes=imagen,
    )
    # === FIN MEJORA V2 ===
    cerrar_figura(fig)

elif numero == 2:
    st.header("Ejercicio 2 · Reconstrucción mediante serie de Fourier")
    datos, fig = construir_ejercicio_02()
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Amplitud", f"{datos['amplitud']:.2f}")
    m2.metric("Periodo (s)", f"{datos['periodo_s']:.2f}")
    m3.metric("f0 (Hz)", f"{datos['frecuencia_fundamental_hz']:.3f}")
    m4.metric("ω0 (rad/s)", f"{datos['frecuencia_angular_rad_s']:.4f}")
    st.write("Aproximaciones:", ", ".join(str(a) for a in datos["armonicos"]) + " armónicos.")
    imagen = figura_a_bytes(fig)
    st.pyplot(fig)
    st.download_button(
        "Descargar PNG (300 dpi)",
        imagen,
        file_name="ejercicio_02_serie_fourier.png",
        mime="image/png",
        key="dl_ex2",
    )
    # === MEJORA V2: exportación de la solución ===
    mo.descargar_solucion_tex(
        st, 2, "Ejercicio 2 · Serie de Fourier de una onda cuadrada",
        {"Amplitud A": "1.00", "Periodo T (s)": "2.00",
         "f0 (Hz)": "0.50", "ω0 (rad/s)": "π"},
        [r"$x(t)=\frac{4A}{\pi}\sum_{n=0}^{\infty}\frac{\sin((2n+1)\omega_0 t)}{2n+1}$"],
        notas="Fenómeno de Gibbs: sobreimpulso cercano al 9 % en las discontinuidades.",
    )
    mo.descargar_solucion_pdf(
        st, 2, "Ejercicio 2 · Serie de Fourier de una onda cuadrada",
        {"Amplitud A": "1.00", "Periodo T (s)": "2.00", "f0 (Hz)": "0.50"},
        ["Serie truncada de armónicos impares; desarrollo completo en el Capítulo III."],
        figura_bytes=imagen,
    )
    # === FIN MEJORA V2 ===
    cerrar_figura(fig)

elif numero in (3, 4, 5, 6, 7, 8, 9, 10):
    render_ejercicio(numero, st, NAVY, GOLD, CYAN, figura_a_bytes)

# === MEJORA V2: páginas nuevas ===
elif menu == "Orfeo: el mito y las ondas":
    mo.pagina_orfeo(st, NAVY, GOLD, CYAN, figura_a_bytes)

elif menu == "Resonancia y FRF (1 GDL)":
    mo.pagina_frf(st, NAVY, GOLD, CYAN, figura_a_bytes)

elif menu == "Glosario y autoevaluación":
    mo.pagina_glosario_quiz(st)
# === FIN MEJORA V2 ===

else:  # Resultados y exportación
    st.header("Resultados y exportación")
    carpeta_graficas = os.path.join(os.path.dirname(__file__), "graficas")
    st.subheader("Carpeta `graficas/`")
    if os.path.isdir(carpeta_graficas):
        archivos = sorted(f for f in os.listdir(carpeta_graficas) if f.lower().endswith(".png"))
        if archivos:
            for archivo in archivos:
                st.write(f"• {archivo}")
        else:
            st.info("Aún no hay gráficas guardadas: ejecuta los ejercicios y descarga sus PNG.")
    st.subheader("Exportación disponible en esta versión")
    st.markdown(
        "- **Gráficas PNG (300 dpi):** en cada módulo y en los diez ejercicios.\n"
        "- **Soluciones `.tex` (LaTeX compilable) y `.pdf`:** en los ejercicios 1 al 10.\n"
        "- **Datos CSV procesados:** en el Laboratorio libre (función propia o archivo CSV).\n"
        "- Las señales de puente y sísmicas son simulaciones didácticas; "
        "los archivos descargados deben conservarse con sus parámetros de configuración."
    )

st.caption("ORFEO ESPECTRAL · Laboratorio de análisis de Fourier · Ingeniería Civil · 10 ejercicios + Laboratorio libre")
