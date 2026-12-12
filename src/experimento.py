"""Ejecuta el experimento completo y guarda los tiempos en results/tiempos.csv.

Uso: python src/experimento.py --n 10000000 --workers 1 2 4 --reps 3
"""
import argparse, csv, os, platform, statistics
from secuencial import ejecutar_secuencial
from paralelo import ejecutar_paralelo


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--n", type=int, default=10_000_000)
    p.add_argument("--workers", type=int, nargs="+", default=[1, 2, 4])
    p.add_argument("--reps", type=int, default=3)
    p.add_argument("--salida", default="results/tiempos.csv")
    a = p.parse_args()
    print(f"Equipo: {platform.processor() or platform.machine()} | nucleos logicos: {os.cpu_count()} | Python {platform.python_version()}")
    print(f"Datos: {a.n:,} valores | repeticiones: {a.reps}\n")
    filas = []
    referencia = None
    for rep in range(1, a.reps + 1):
        r, t = ejecutar_secuencial(a.n)
        referencia = r
        filas.append(["secuencial", 1, rep, round(t, 4), r])
        print(f"secuencial   prueba {rep}: {t:.3f} s")
    for w in a.workers:
        for rep in range(1, a.reps + 1):
            r, t = ejecutar_paralelo(a.n, w)
            assert abs(r - referencia) / abs(referencia) < 1e-9, "El resultado paralelo no coincide"
            filas.append(["paralelo", w, rep, round(t, 4), r])
            print(f"paralelo {w} workers prueba {rep}: {t:.3f} s")
    os.makedirs(os.path.dirname(a.salida), exist_ok=True)
    with open(a.salida, "w", newline="") as fh:
        wr = csv.writer(fh)
        wr.writerow(["version", "workers", "prueba", "tiempo_s", "resultado"])
        wr.writerows(filas)
    print("\nResumen (promedio de", a.reps, "pruebas):")
    t1 = statistics.mean(f[3] for f in filas if f[0] == "paralelo" and f[1] == 1)
    for w in a.workers:
        tp = statistics.mean(f[3] for f in filas if f[0] == "paralelo" and f[1] == w)
        print(f"  {w} workers: {tp:.3f} s | speedup {t1/tp:.2f} | eficiencia {t1/tp/w:.2f}")
    print(f"Resultados guardados en {a.salida}")


if __name__ == "__main__":
    main()
