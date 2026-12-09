"""Ejercicio 2 - Reconstrucción mediante serie de Fourier (onda cuadrada).

Uso como módulo:  from ejercicios.ejercicio_02 import construir
Uso directo:      python ejercicios/ejercicio_02.py
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from fourier import onda_cuadrada, serie_fourier_cuadrada

ARMONICOS_BASE = (1, 3, 5, 15)


def construir(amplitud=1.0, periodo=2.0):
    """Devuelve (datos: dict, fig: matplotlib Figure)."""
    t = np.linspace(-2.0, 2.0, 2000)
    original = onda_cuadrada(t, amplitud, periodo)

    datos = {
        "amplitud": float(amplitud),
        "periodo_s": float(periodo),
        "frecuencia_fundamental_hz": float(1.0 / periodo),
        "frecuencia_angular_rad_s": float(2.0 * np.pi / periodo),
        "armonicos": list(ARMONICOS_BASE),
    }

    fig, ax = plt.subplots(figsize=(11, 6))
    ax.plot(t, original, color="black", linewidth=2, label="Onda cuadrada original")
    for n in ARMONICOS_BASE:
        etiqueta = f"{n} armonico" if n == 1 else f"{n} armonicos"
        ax.plot(t, serie_fourier_cuadrada(t, amplitud, periodo, n), label=etiqueta)

    ax.set_xlabel("Tiempo (s)")
    ax.set_ylabel("Amplitud")
    ax.set_title("Reconstrucción de una onda cuadrada mediante serie de Fourier")
    ax.grid(True, alpha=0.3)
    ax.legend()
    fig.tight_layout()
    return datos, fig


if __name__ == "__main__":
    datos, fig = construir()
    print("ORFEO ESPECTRAL - EJERCICIO 2")
    print("--------------------------------")
    print(f"Amplitud: {datos['amplitud']}")
    print(f"Periodo: {datos['periodo_s']} s")
    print(f"Frecuencia fundamental: {datos['frecuencia_fundamental_hz']} Hz")
    print(f"Frecuencia angular: {datos['frecuencia_angular_rad_s']:.4f} rad/s")
    print("Aproximaciones realizadas: 1, 3, 5 y 15 armonicos")

    raiz = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    fig.savefig(os.path.join(raiz, "graficas", "ejercicio_02_serie_fourier.png"), dpi=300)
    plt.show()
