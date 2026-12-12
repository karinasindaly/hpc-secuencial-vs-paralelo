"""Versión secuencial: un solo proceso recorre todos los datos."""
import time
from operaciones import procesar_rango


def ejecutar_secuencial(n):
    t0 = time.perf_counter()
    resultado = procesar_rango(1, n + 1)
    return resultado, time.perf_counter() - t0


if __name__ == "__main__":
    r, t = ejecutar_secuencial(10_000_000)
    print(f"Resultado: {r:.6e}  Tiempo: {t:.3f} s")
