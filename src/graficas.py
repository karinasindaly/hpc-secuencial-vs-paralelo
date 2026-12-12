"""Genera las gráficas de rendimiento a partir de results/tiempos.csv."""
import csv, statistics
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

filas = list(csv.DictReader(open("results/tiempos.csv")))
sec = statistics.mean(float(f["tiempo_s"]) for f in filas if f["version"] == "secuencial")
workers = sorted({int(f["workers"]) for f in filas if f["version"] == "paralelo"})
prom = [statistics.mean(float(f["tiempo_s"]) for f in filas if f["version"] == "paralelo" and int(f["workers"]) == w) for w in workers]
t1 = prom[0]
speedup = [t1 / t for t in prom]
eficiencia = [s / w for s, w in zip(speedup, workers)]

with open("results/resumen.csv", "w", newline="") as fh:
    wr = csv.writer(fh)
    wr.writerow(["workers", "tiempo_promedio_s", "speedup", "eficiencia"])
    for w, t, s, e in zip(workers, prom, speedup, eficiencia):
        wr.writerow([w, f"{t:.3f}", f"{s:.2f}", f"{e:.2f}"])
    wr.writerow(["secuencial", f"{sec:.3f}", "", ""])

fig, ax = plt.subplots(1, 3, figsize=(14, 4.2))
ax[0].plot(workers, prom, "o-", color="#1F3366", lw=2, label="Paralelo")
ax[0].axhline(sec, color="#C8102E", ls="--", label="Secuencial")
ax[0].set(title="Workers vs tiempo de ejecución", xlabel="Workers", ylabel="Tiempo promedio (s)", xticks=workers)
ax[0].legend()
ax[1].plot(workers, speedup, "o-", color="#2E8B57", lw=2, label="Medido")
ax[1].plot(workers, workers, ":", color="gray", label="Ideal (lineal)")
ax[1].set(title="Workers vs speedup", xlabel="Workers", ylabel="Speedup S = T1/Tp", xticks=workers)
ax[1].legend()
ax[2].bar([str(w) for w in workers], eficiencia, color="#D2691E")
ax[2].axhline(1, color="gray", ls=":")
ax[2].set(title="Workers vs eficiencia", xlabel="Workers", ylabel="Eficiencia E = S/p", ylim=(0, 1.15))
for i, e in enumerate(eficiencia):
    ax[2].annotate(f"{e:.2f}", (i, e), ha="center", va="bottom")
plt.tight_layout()
plt.savefig("results/rendimiento.png", dpi=160)
print(open("results/resumen.csv").read())
print("Grafica guardada en results/rendimiento.png")
