"""Generación de señales periódicas básicas y sus parámetros característicos."""

import numpy as np


def vector_tiempo(t_inicio=0.0, t_fin=1.0, n=1000):
    """Vector uniforme de tiempo en segundos."""
    return np.linspace(t_inicio, t_fin, n)


def cosenoidal(amplitud, frecuencia_hz, fase_rad, t):
    """x(t) = A * cos(2*pi*f*t + phi)."""
    omega = 2.0 * np.pi * frecuencia_hz
    return amplitud * np.cos(omega * t + fase_rad)


def caracteristicas_coseno(amplitud, frecuencia_hz, fase_rad):
    """Diccionario con A, f, omega, T y phi en radianes y grados."""
    return {
        "amplitud": float(amplitud),
        "frecuencia_hz": float(frecuencia_hz),
        "frecuencia_angular_rad_s": float(2.0 * np.pi * frecuencia_hz),
        "periodo_s": float(1.0 / frecuencia_hz),
        "fase_rad": float(fase_rad),
        "fase_grados": float(np.degrees(fase_rad)),
    }
