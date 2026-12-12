"""Operación matemática que se aplica a cada dato.

f(x) = sqrt(x) + x^2 + sin(x) + cos(x) + log(x)
"""
import math


def f(x):
    return math.sqrt(x) + x * x + math.sin(x) + math.cos(x) + math.log(x)


def procesar_rango(inicio, fin):
    """Aplica f(x) a todos los enteros del intervalo [inicio, fin) y devuelve la suma."""
    total = 0.0
    for x in range(inicio, fin):
        total += f(x)
    return total


def dividir_trabajo(n, partes):
    """Divide el intervalo [1, n] en `partes` bloques contiguos de tamaño casi igual."""
    tam = n // partes
    bloques = []
    inicio = 1
    for i in range(partes):
        fin = n + 1 if i == partes - 1 else inicio + tam
        bloques.append((inicio, fin))
        inicio = fin
    return bloques
