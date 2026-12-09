"""Aplicaciones a vibración estructural e ingeniería civil.

Modelo de un sistema de un grado de libertad (1 GDL) amortiguado.
"""

import numpy as np


def vibra_libre_amortiguada(t, desplazamiento_inicial=1.0,
                            frecuencia_natural=10.0, razon_amortiguamiento=0.05):
    """Respuesta libre subamortiguada x(t) = A0 * exp(-zeta*wn*t) * cos(wd*t)."""
    wn = frecuencia_natural
    zeta = razon_amortiguamiento
    wd = wn * np.sqrt(max(0.0, 1.0 - zeta ** 2))
    return desplazamiento_inicial * np.exp(-zeta * wn * t) * np.cos(wd * t)


def frecuencia_natural_masa_resorte(k, m):
    """Frecuencia natural angular wn = sqrt(k/m) de un sistema masa-resorte."""
    return float(np.sqrt(k / m))
