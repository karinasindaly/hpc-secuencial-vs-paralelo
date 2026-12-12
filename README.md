# Ejecución secuencial vs paralela en Python (HPC)

Proyecto práctico del Primer Parcial de **Cómputo de Alto Rendimiento** (Universidad Politécnica de Querétaro).

**Alumna:** Karina Sindaly Pérez Lumbreras (125055536, IDIA 211)
**Docente:** José Javier Moya Moya

> **Nota sobre el equipo:** la actividad era para equipos de 3, pero la hice de forma individual como recuperación del parcial. Por eso yo hice todas las ramas `feature`, los Pull Requests y sus revisiones.

## Objetivo
Comparar la ejecución **secuencial** y **paralela** de un programa de cómputo intensivo en Python, y medir el tiempo, el speedup y la eficiencia con 1, 2, 4 y 8 workers.

## Problema
Para cada entero `x` en el intervalo `[1, 10 000 000]` se calcula

    f(x) = √x + x² + sin(x) + cos(x) + log(x)

y se suman todos los resultados. Son 10 millones de evaluaciones y 5 operaciones matemáticas por dato.

## Estructura
```
src/operaciones.py   → f(x), procesamiento de un rango y división del trabajo en bloques
src/secuencial.py    → versión secuencial (un solo proceso)
src/paralelo.py      → versión paralela con concurrent.futures.ProcessPoolExecutor
src/experimento.py   → corre secuencial + paralelo (1, 2, 4, 8 workers) × 3 pruebas y guarda CSV
src/graficas.py      → genera results/rendimiento.png y results/resumen.csv
results/             → tiempos crudos, resumen, salida de la terminal y gráfica
```

## Implementación paralela
- Los datos se dividen en `p` bloques contiguos del mismo tamaño (`dividir_trabajo`). Cada worker procesa un bloque y devuelve su suma parcial, y al final se suman los parciales.
- Uso **procesos** (`ProcessPoolExecutor`) y no hilos, porque el cálculo es CPU-bound y el GIL de Python no deja que varios hilos ejecuten código Python al mismo tiempo.
- El programa verifica que el resultado paralelo coincida con el secuencial (error relativo < 1e-9).

## Requisitos e instalación
- Python ≥ 3.10
```bash
git clone https://github.com/karinasindaly/hpc-secuencial-vs-paralelo.git
cd hpc-secuencial-vs-paralelo
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

## Ejecución
```bash
python src/experimento.py --n 10000000 --workers 1 2 4 8 --reps 3
python src/graficas.py
```

## Equipo de prueba
Laptop con AMD Ryzen 5 8645HS (6 núcleos / 12 hilos). Las pruebas corrieron en un entorno Linux con **4 núcleos lógicos** asignados, Python 3.10.12.

## Resultados (10 000 000 de datos)

| Workers | Prueba 1 | Prueba 2 | Prueba 3 | **Promedio** | Speedup S = T₁/Tₚ | Eficiencia E = S/p |
|---|---|---|---|---|---|---|
| Secuencial | 6.613 s | 6.457 s | 6.549 s | **6.540 s** | — | — |
| 1 | 6.471 s | 6.680 s | 6.397 s | **6.516 s** | 1.00 | 1.00 |
| 2 | 3.518 s | 3.528 s | 3.683 s | **3.576 s** | 1.82 | 0.91 |
| 4 | 2.031 s | 2.033 s | 2.078 s | **2.047 s** | 3.18 | 0.80 |
| 8 | 2.039 s | 2.260 s | 2.285 s | **2.195 s** | 2.97 | 0.37 |

![Rendimiento](results/rendimiento.png)

## Análisis de resultados

**¿La ejecución paralela fue más rápida que la secuencial?**
Sí. Con 2 workers bajó de 6.54 s a 3.58 s, y con 4 workers a 2.05 s, que es 3.2 veces más rápido. Con 1 worker tarda lo mismo que la versión secuencial, porque hace el mismo trabajo más el pequeño costo de crear el proceso.

**¿Qué número de workers obtuvo el menor tiempo?**
**4 workers**, con 2.047 s en promedio.

**¿Duplicar el número de workers duplicó el rendimiento? ¿Por qué?**
No del todo. Pasar de 1 a 2 dio un speedup de 1.82 y no de 2, y pasar de 2 a 4 dio 3.18 y no 4. La eficiencia bajó de 1.00 a 0.91 y luego a 0.80. La razón es que siempre hay un costo extra: crear los procesos, repartir los bloques, regresar y sumar los resultados (overhead), además de que los núcleos comparten caché, memoria y frecuencia de reloj. Según la Ley de Amdahl, la parte que no se paraleliza limita la aceleración.

**¿Por qué el problema seleccionado puede paralelizarse?**
Porque cada `f(x)` es **independiente**: el cálculo de un dato no depende de ningún otro. Los datos se pueden partir en bloques, procesarse al mismo tiempo y al final solo se suman los resultados parciales (es un problema *embarrassingly parallel* con una reducción final).

**¿En qué momento agregar más workers deja de ser beneficioso?**
Cuando el número de workers supera los núcleos disponibles. Con 8 workers en 4 núcleos el tiempo **empeoró** (2.195 s contra 2.047 s) y la eficiencia cayó a 0.37: los procesos compiten por los mismos núcleos y el sistema operativo gasta tiempo cambiando entre ellos, además del costo de crear más procesos.

**¿Qué limitaciones tiene el hardware utilizado?**
Solo hay 4 núcleos lógicos disponibles para el experimento, una sola memoria RAM compartida y no hay red de alta velocidad ni más nodos. La laptop además ajusta su frecuencia por temperatura y batería, lo que provoca variación entre pruebas (de hasta ±0.2 s). Python agrega overhead de interpretación y no aprovecha instrucciones SIMD en este código.

**¿Este experimento representa HPC o solamente demuestra principios utilizados en HPC?**
**Solo demuestra principios de HPC.** Un sistema HPC real tiene cientos o miles de nodos conectados por red de baja latencia, un planificador de trabajos (Slurm), almacenamiento paralelo y comunicación entre nodos (MPI). Aquí todo corre en una sola máquina con memoria compartida. Aun así se aplican los mismos principios: dividir el problema, ejecutar en paralelo, medir tiempos, calcular speedup y eficiencia y reconocer los límites de escalabilidad.

## Flujo de trabajo con GitFlow
GitFlow organiza el trabajo en ramas con funciones distintas:
- **`main`**: solo código estable y entregado.
- **`develop`**: integra las funcionalidades terminadas.
- **`feature/*`**: una rama por funcionalidad, creada desde `develop`.

Cada `feature` se integra a `develop` mediante un **Pull Request** (PR), donde se revisa el código antes de unirlo. Cuando `develop` está estable, se abre un PR hacia `main`. Nunca se desarrolla directamente sobre `main`.

Ramas usadas en este proyecto:
| Rama | Contenido | PR |
|---|---|---|
| `feature/procesamiento-secuencial` | f(x), división del trabajo y versión secuencial | → develop |
| `feature/procesamiento-paralelo` | versión paralela y script de experimentos | → develop |
| `feature/graficas-resultados` | gráficas y mediciones | → develop |
| `feature/documentacion` | README con resultados y análisis | → develop |
| `develop` | integración final | → main |

## Conclusiones
La paralelización con procesos redujo el tiempo de 6.5 s a 2.0 s (speedup de 3.18 con 4 workers). La mejora no es lineal por el overhead de crear procesos y combinar resultados, y deja de crecer cuando hay más workers que núcleos. El número óptimo de workers depende del hardware, así que siempre hay que medir.
