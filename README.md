# Orfeo Espectral · Laboratorio de análisis de Fourier (Ingeniería Civil)

Versión **2 (mejorada)**: interfaz Streamlit con 22 secciones, 10 ejercicios
graduados (Básico / Medio / Avanzado), desarrollo paso a paso, exportación
PNG + LaTeX (.tex) + PDF, página dedicada a Orfeo, curva de respuesta en
frecuencia |H(ω)|, glosario y autoevaluación, y detector robusto de picos
en el ejercicio de vibración de puente.

## Estructura (raíz del repositorio)

```
app.py                   Interfaz principal (archivo que ejecuta la nube)
mejoras_orfeo.py         Módulo v2: niveles, pasos, exportación, páginas nuevas, FRF, quiz
senales.py               Generación de señales cosenoidales y parámetros
fourier.py               Onda cuadrada, serie de Fourier y espectro FFT
muestreo.py              Nyquist y frecuencia aparente por aliasing
aplicaciones_civiles.py  Vibración libre amortiguada de 1 GDL
ejercicio_01.py          Señal sinusoidal
ejercicio_02.py          Serie de Fourier de onda cuadrada
ejercicios_03_10.py      Ejercicios 3 a 10 (incluye detector robusto de picos)
requirements.txt         Dependencias (Streamlit, NumPy, Matplotlib, Pandas, ReportLab)
README.md                Este archivo
capturas/                Evidencias de prueba de la versión 2
```

## Novedades de la versión 2

1. **Niveles:** Básico (Ej. 1–3), Medio (Ej. 4–7), Avanzado (Ej. 8–10), con pastilla de color en cada ejercicio.
2. **Desarrollo paso a paso:** panel desplegable con los pasos analíticos esenciales de cada ejercicio.
3. **Exportación:** cada ejercicio descarga PNG (300 dpi), solución `.tex` compilable y solución `.pdf`; el Laboratorio libre descarga CSV.
4. **Página "Orfeo: el mito y las ondas":** analogía entre la lira y los armónicos de Fourier, con figura de componentes senoidales.
5. **Página "Resonancia y FRF (1 GDL)":** curva |H(r)| con pico según la razón de amortiguamiento; glosario de 16 términos y autoevaluación de 7 preguntas con calificación.
6. **Ejercicio 9 corregido:** el detector usa máximos locales prominentes (separación mínima 0,30 Hz) y reporta las frecuencias modales 1,50 Hz y 4,20 Hz, en lugar de los dos bins de mayor magnitud.

## Despliegue en Streamlit Community Cloud (gratis)

1. Sube **todos estos archivos a la raíz** de un repositorio público de GitHub.
2. En https://share.streamlit.io → **Create app** → elige el repositorio, rama `main`, archivo principal `app.py` → **Deploy!**.
3. La nube instala `requirements.txt` (incluye `reportlab` para el PDF).
4. La app se duerme sin visitas y se despierta al abrir el enlace.

## Ejecución local

```
pip install -r requirements.txt
streamlit run app.py
```

## Nota académica

Los ejercicios 9 y 10 usan señales sintéticas con fines didácticos; no son
registros de campo y no permiten diagnosticar estructuras reales. El
desarrollo algebraico completo de cada ejercicio se entrega en el informe
académico (Capítulo III); la aplicación lo contrasta numéricamente.
