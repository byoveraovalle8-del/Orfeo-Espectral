"""Serie de Fourier, onda cuadrada y análisis espectral con FFT (NumPy)."""

import numpy as np


def onda_cuadrada(t, amplitud=1.0, periodo=2.0):
    """Onda cuadrada simétrica +/-amplitud con el signo de sen(omega0 t)."""
    w0 = 2.0 * np.pi / periodo
    return np.where(np.sin(w0 * t) >= 0.0, amplitud, -amplitud)


def serie_fourier_cuadrada(t, amplitud=1.0, periodo=2.0, num_armonicos=15):
    """Reconstrucción truncada de la onda cuadrada con armónicos impares.

    x(t) = (4A/pi) * sum_{n=0}^{N-1} sin((2n+1) w0 t)/(2n+1)
    """
    w0 = 2.0 * np.pi / periodo
    resultado = np.zeros_like(t, dtype=float)
    for n in range(num_armonicos):
        k = 2 * n + 1
        resultado += np.sin(k * w0 * t) / k
    return (4.0 * amplitud / np.pi) * resultado


def armonicos_impares(numero):
    """Lista de los primeros 'numero' armónicos impares: 1, 3, 5, ..."""
    return [2 * n + 1 for n in range(numero)]


def espectro_fft(x, frecuencia_muestreo):
    """Espectro de magnitud de una señal real mediante rFFT.

    Devuelve (frecuencias Hz, magnitud normalizada).
    """
    x = np.asarray(x, dtype=float)
    n = len(x)
    X = np.fft.rfft(x)
    frecuencias = np.fft.rfftfreq(n, d=1.0 / frecuencia_muestreo)
    magnitud = np.abs(X) / n
    return frecuencias, magnitud
