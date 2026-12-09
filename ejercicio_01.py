"""Ejercicio 1 - Identificación de una señal sinusoidal.

Uso como módulo:  from ejercicios.ejercicio_01 import construir
Uso directo:      python ejercicios/ejercicio_01.py
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from senales import vector_tiempo, cosenoidal, caracteristicas_coseno


def construir(amplitud=0.04, frecuencia=2.0, fase=np.pi / 3):
    """Devuelve (datos: dict, fig: matplotlib Figure)."""
    datos = caracteristicas_coseno(amplitud, frecuencia, fase)
    t = vector_tiempo(0.0, 2.0, 1000)
    x = cosenoidal(amplitud, frecuencia, fase, t)

    fig, ax = plt.subplots(figsize=(10, 5))
    ax.plot(t, x, linewidth=2, label="x(t)")
    ax.axhline(0, linewidth=0.8)
    ax.set_xlabel("Tiempo (s)")
    ax.set_ylabel("Desplazamiento (m)")
    ax.set_title("Ejercicio 1 - Señal sinusoidal")
    ax.grid(True, alpha=0.3)
    ax.legend()
    fig.tight_layout()
    return datos, fig


if __name__ == "__main__":
    datos, fig = construir()
    print("ORFEO ESPECTRAL - EJERCICIO 1")
    print("--------------------------------")
    print(f"Amplitud: {datos['amplitud']:.4f} m")
    print(f"Frecuencia: {datos['frecuencia_hz']:.2f} Hz")
    print(f"Frecuencia angular: {datos['frecuencia_angular_rad_s']:.4f} rad/s")
    print(f"Periodo: {datos['periodo_s']:.4f} s")
    print(f"Fase inicial: {datos['fase_rad']:.4f} rad")
    print(f"Fase inicial: {datos['fase_grados']:.2f} grados")

    raiz = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    fig.savefig(os.path.join(raiz, "graficas", "ejercicio_01_senal_sinusoidal.png"), dpi=300)
    plt.show()
