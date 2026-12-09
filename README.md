# Orfeo Espectral · Laboratorio de análisis de Fourier (Ingeniería Civil)

Versión para alojar en **Streamlit Community Cloud**: todos los archivos Python en la
raíz del repositorio. Interfaz Streamlit con 10 ejercicios y laboratorio libre.

## Estructura (raíz del repositorio)

```
app.py                  Interfaz principal (archivo que ejecuta la nube)
senales.py              Generación de señales cosenoidales y sus parámetros
fourier.py              Onda cuadrada, serie de Fourier y espectro FFT
muestreo.py             Nyquist y frecuencia aparente por aliasing
aplicaciones_civiles.py Vibración libre amortiguada de 1 GDL
ejercicio_01.py         Señal sinusoidal
ejercicio_02.py         Serie de Fourier de onda cuadrada
ejercicios_03_10.py     Ejercicios 3 a 10
requirements.txt        Dependencias
```

## Despliegue en Streamlit Community Cloud (gratis)

1. Crea un repositorio **público** en GitHub.
2. Sube **todos estos archivos a la raíz** (carpetas no necesarias en esta versión).
3. En https://share.streamlit.io → **Create app** → elige el repositorio,
   branch `main`, archivo principal `app.py` → **Deploy!**.
4. La dirección pública queda como `https://<usuario>-<repo>-xxxx.streamlit.app`.

La app se duerme sin visitas y se despierta al abrir el enlace.

## Ejecución local

```
pip install -r requirements.txt
streamlit run app.py
```
