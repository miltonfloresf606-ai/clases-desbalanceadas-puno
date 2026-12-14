"""
04_tecnicas_balanceo.py
Aplica 4 tecnicas de balanceo (Undersampling, Oversampling, SMOTE, Class Weight) a
los 3 algoritmos y las compara con el modelo sin balanceo.

IMPORTANTE (sin fuga de informacion): el remuestreo esta DENTRO del pipeline, por lo
que solo se aplica a los datos de entrenamiento. El conjunto de prueba nunca se
remuestrea. En la validacion cruzada, el remuestreo se rehace dentro de cada
particion de entrenamiento.

Salida: results/tables/04_*.csv
"""
# %% 1. Importar bibliotecas
import sys
import time
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1] if "__file__" in globals() else Path.cwd()
sys.path.insert(0, str(RAIZ / "src"))
from comun import *  # noqa: E402,F403
from sklearn.model_selection import StratifiedKFold, cross_validate  # noqa: E402

df = cargar_modelado()
X_tr, X_te, y_tr, y_te = dividir(df)
print("Entrenamiento:", len(y_tr), "| Prueba:", len(y_te))

# %% 2. Efecto de cada tecnica sobre el tamano del entrenamiento (solo informativo)
Xp = construir_modelo("Regresion logistica")[0].fit_transform(X_tr)
for nombre, mk in MUESTREADORES.items():
    _, y_r = mk().fit_resample(Xp, y_tr)
    print(f"{nombre:14s} -> {len(y_r):6d} registros; vende = {y_r.mean():.1%}")

# %% 3. Evaluacion en el conjunto de prueba: 3 algoritmos x 5 metodos
filas, probs = [], {"y_real": y_te.values}
for alg in ALGORITMOS:
    for met in METODOS:
        t0 = time.time()
        modelo = construir_modelo(alg, met).fit(X_tr, y_tr)
        pred = modelo.predict(X_te)
        prob = modelo.predict_proba(X_te)[:, 1]
        filas.append({"Algoritmo": alg, "Metodo": met, **evaluar(y_te, pred, prob)})
        probs[f"{alg}|{met}"] = prob
        print(f"{alg:20s} {met:14s} {time.time() - t0:5.1f} s")
res = pd.DataFrame(filas)
res.to_csv(TAB / "04_resultados_prueba.csv", index=False)
pd.DataFrame(probs).to_csv(TAB / "04_probabilidades_prueba.csv", index=False)
print(res.drop(columns=["TN", "FP", "FN", "TP"]).round(3).to_string(index=False))

# %% 4. Validacion cruzada estratificada (5 particiones) dentro del entrenamiento
# El pipeline remuestrea solo la parte de entrenamiento de cada particion.
cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=SEMILLA)
scoring = {"F1 macro": "f1_macro", "Balanced Accuracy": "balanced_accuracy",
           "Recall": "recall", "PR-AUC": "average_precision"}
filas_cv = []
for alg in ALGORITMOS:
    for met in METODOS:
        t0 = time.time()
        r = cross_validate(construir_modelo(alg, met), X_tr, y_tr, cv=cv, scoring=scoring)
        fila = {"Algoritmo": alg, "Metodo": met}
        for k in scoring:
            v = r[f"test_{k}"]
            fila[f"{k} media"], fila[f"{k} desv"] = v.mean(), v.std()
        filas_cv.append(fila)
        print(f"CV {alg:20s} {met:14s} {time.time() - t0:5.1f} s")
cvdf = pd.DataFrame(filas_cv)
cvdf.to_csv(TAB / "04_validacion_cruzada.csv", index=False)
print(cvdf.round(3).to_string(index=False))
