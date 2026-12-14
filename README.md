# Clases desbalanceadas: ¿un registro de cultivo en Puno vende su cosecha?

Trabajo académico (FINESI – UNA Puno). Autor: Milton Flores Flores.

## Problema
Clasificación binaria con clases desbalanceadas: predecir si un registro de cultivo
(parcela-cultivo-año) **vende** (clase 1, 13.94 %) o **no vende** (clase 0, 86.06 %).
Razón de desbalance: 6.17 : 1.

## Datos
- Fuente: INEI, Encuesta Nacional Agropecuaria (ENA), capítulo de cultivos, Puno, 2015–2025 (sin 2020).
- Procedencia y detalles: `data/raw/LEEME_datos.md`.
- Base de modelado: 73,304 registros y 13 columnas (tras quitar 5,844 duplicados exactos).
- Se excluyeron ventas, precio, consumo, semilla, alimento animal y marcas de anomalía (fuga de información).

## Métodos
Regresión logística, árbol de decisión y Random Forest, con 5 variantes: sin balanceo,
undersampling, oversampling, SMOTE y class weight. División estratificada 80/20 (semilla 42),
validación cruzada estratificada de 5 particiones, y balanceo solo dentro del entrenamiento (pipelines).

## Resultados (conjunto de prueba, Random Forest)
| Método | Precision | Recall | F1 macro | Bal. Acc. | PR-AUC |
|---|---|---|---|---|---|
| Sin balanceo | .816 | .412 | .747 | .699 | .673 |
| Undersampling | .422 | .754 | .715 | .793 | .663 |
| Oversampling | .487 | .701 | .744 | .791 | .676 |
| SMOTE | .545 | .644 | .758 | .779 | .669 |
| Class Weight | .452 | .740 | .731 | .797 | .672 |

Mejor por F1 macro en validación cruzada: Random Forest + SMOTE (0.761).
Tablas completas en `results/tables/` y figuras en `results/figures/`.

## Cómo reproducir
```bash
pip install -r requirements.txt
python src/01_preparacion_datos.py
python src/02_analisis_exploratorio.py
python src/03_modelo_base.py
python src/04_tecnicas_balanceo.py
python src/05_comparacion_modelos.py
```
Los scripts también se pueden ejecutar por celdas (`# %%`) en Positron.
`ena_puno_2015_2025.csv` ya está incluido; el Excel completo (133 MB) no se sube a GitHub.

## Limitaciones
- 26.6 % de las filas de prueba tienen una copia exacta en entrenamiento (sin identificador de productor);
  al evaluar solo las filas sin copia los resultados no empeoran.
- Umbral de decisión fijo (0.5) e hiperparámetros no optimizados.
- SMOTE se aplica tras la codificación one-hot.
- Resultados válidos para Puno en esta base.

## Estructura
```
data/raw, data/processed   datos
src/                       scripts 01–05 y comun.py
results/tables, figures    salidas
notebooks/, docs/          material de apoyo
```
