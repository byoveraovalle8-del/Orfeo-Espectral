# LEEME — Cómo subir la versión 2 mejorada de Orfeo Espectral

Esta carpeta ya contiene **toda la aplicación lista**. No necesitas editar código:
solo comprobarla en tu equipo y subir los archivos a GitHub.

## Qué cambió frente a la versión 1

| Mejora | Dónde se ve |
|---|---|
| 1. Niveles Básico / Medio / Avanzado | Pastilla de color arriba de cada ejercicio |
| 2. Desarrollo paso a paso | Panel desplegable 🧮 en cada ejercicio |
| 3. Botones `.tex` y `.pdf` de la solución | Debajo de cada gráfica de ejercicio |
| 4. Página dedicada a Orfeo | Menú lateral → "Orfeo: el mito y las ondas" |
| 5. Curva \|H(ω)\| de resonancia + glosario + quiz | Menú: "Resonancia y FRF (1 GDL)" y "Glosario y autoevaluación" |
| 6. Ejercicio 9 corregido | Reporta **1,50 Hz y 4,20 Hz** (antes mostraba 1,50 y 1,55) |

Menú lateral: **22 entradas** (antes 19).

## Paso A — Probar en tu Windows (opcional pero recomendado)

1. Guarda esta carpeta en tu equipo, por ejemplo `Escritorio\Orfeo-Mejorada`.
2. Abre PowerShell en esa carpeta:

```powershell
cd Desktop\Orfeo-Mejorada
pip install -r requirements.txt
streamlit run app.py
```

3. Se abre solo `http://localhost:8501`. Recorre la checklist:
   - [ ] Ejercicio 9 muestra "1.50 Hz, 4.20 Hz".
   - [ ] Cada ejercicio tiene pastilla de nivel y expander de pasos.
   - [ ] Botones `.tex` y `.pdf` funcionan en un ejercicio cualquiera.
   - [ ] Página de Orfeo con la figura de armónicos.
   - [ ] Página FRF con la curva y el pico.
   - [ ] Glosario desplegable y botón "Calificar autoevaluación".

## Paso B — Subir a GitHub (forma más sencilla, sin Git en consola)

1. Entra a tu repositorio `Orfeo-Espectral` en github.com.
2. **Add file → Upload files**.
3. Arrastra todos los archivos de esta carpeta (incluyendo `mejoras_orfeo.py`
   y el `requirements.txt` actualizado). Cuando pregunte, **reemplaza** los
   archivos `app.py`, `ejercicios_03_10.py` y `README.md` existentes.
4. Pulsa **Commit changes**.
5. Abre tu app en Streamlit Community Cloud: en el panel de la app usa
   **Reboot / Rebranch deploy**, o espera 1–3 minutos a que reconstruya sola.
6. Abre el enlace público y repite la checklist del Paso A.

> Si en Cloud falta el botón PDF: en el panel de la app → **Settings →
> Third-party dependencies** ya las lee de `requirements.txt`; haz un
> **Reboot**. El botón `.tex` funciona sin dependencias adicionales.

## Paso C — Ajustar el informe (solo una frase)

Si publicas esta versión 2, en el PDF del informe cambia:

- "diecinueve secciones" → **"veintidós secciones"**.
- En 4.5.3 puedes decir que los ejercicios descargan PNG, `.tex` y `.pdf`, y
  que el Laboratorio libre descarga CSV.
- La sección 4.10 (plan de mejora) pasa a ser "implementación de la versión 2".

Los textos exactos para pegar están en `Correcciones_Redaccion_Informe.md`
(carpeta superior del proyecto).

## Archivos que debes subir sí o sí

`app.py` · `mejoras_orfeo.py` · `ejercicios_03_10.py` · `ejercicio_01.py` ·
`ejercicio_02.py` · `senales.py` · `fourier.py` · `muestreo.py` ·
`aplicaciones_civiles.py` · `requirements.txt` · `README.md`

La carpeta `capturas/` son evidencias de prueba; no es necesaria para el
funcionamiento, pero puedes subirla como respaldo.
