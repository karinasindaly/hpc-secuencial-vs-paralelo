"""Versión paralela con concurrent.futures.ProcessPoolExecutor.

Se usan procesos (no hilos) porque el cálculo es CPU-bound y el GIL de Python
impide que varios hilos ejecuten código Python al mismo tiempo.
"""
import time
from concurrent.futures import ProcessPoolExecutor
from operaciones import procesar_rango, dividir_trabajo


def ejecutar_paralelo(n, workers):
    bloques = dividir_trabajo(n, workers)
    t0 = time.perf_counter()
    with ProcessPoolExecutor(max_workers=workers) as ex:
        parciales = ex.map(procesar_rango, [b[0] for b in bloques], [b[1] for b in bloques])
        resultado = sum(parciales)
    return resultado, time.perf_counter() - t0


if __name__ == "__main__":
    for w in (1, 2, 4):
        r, t = ejecutar_paralelo(10_000_000, w)
        print(f"{w} workers -> {t:.3f} s (resultado {r:.6e})")
