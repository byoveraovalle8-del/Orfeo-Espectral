"""Muestreo digital: teorema de Nyquist y aliasing."""


def frecuencia_nyquist(frecuencia_maxima):
    """Frecuencia de muestreo mínima para no perder la señal: fs >= 2*fmax."""
    return 2.0 * frecuencia_maxima


def frecuencia_alias(frecuencia_senal, frecuencia_muestreo):
    """Frecuencia aparente que ve el sistema tras el muestreo (plegamiento)."""
    f = abs(frecuencia_senal) % frecuencia_muestreo
    if f > frecuencia_muestreo / 2.0:
        f = frecuencia_muestreo - f
    return f
