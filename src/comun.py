"""
comun.py - Parametros y funciones compartidas por todos los scripts.
Aqui se define: rutas, variables, preprocesamiento, modelos, metodos de balanceo
y metricas. Asi todos los scripts usan exactamente lo mismo.
"""
from pathlib import Path

import numpy as np
import pandas as pd
from imblearn.over_sampling import SMOTE, RandomOverSampler
from imblearn.pipeline import Pipeline
from imblearn.under_sampling import RandomUnderSampler
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (accuracy_score, average_precision_score,
                             balanced_accuracy_score, confusion_matrix,
                             f1_score, precision_score, recall_score,
                             roc_auc_score)
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import FunctionTransformer, OneHotEncoder, StandardScaler
from sklearn.tree import DecisionTreeClassifier

# ---------------------------------------------------------------- rutas
RAIZ = Path(__file__).resolve().parents[1]
RAW = RAIZ / "data" / "raw"
PROC = RAIZ / "data" / "processed"
FIG = RAIZ / "results" / "figures"
TAB = RAIZ / "results" / "tables"
for _d in (RAW, PROC, FIG, TAB):
    _d.mkdir(parents=True, exist_ok=True)

SEMILLA = 42                      # semilla unica: resultados reproducibles
ANIOS = [2015, 2016, 2017, 2018, 2019, 2021, 2022, 2023, 2024, 2025]  # 2020 no hubo ENA

# ------------------------------------------------------------- variables
OBJETIVO = "vende"                # 1 = el cultivo se vende (clase minoritaria)
NUM = ["sup_cosechada_ha", "sup_sembrada_ha", "produccion_kg",
       "rendimiento_kg_ha", "meses_siembra_cosecha", "n_cosechas"]
CAT = ["cultivo_grupo", "region_natural", "tipo_cultivo", "tenencia",
       "fuente_agua", "anio"]

METODOS = ["Sin balanceo", "Undersampling", "Oversampling", "SMOTE", "Class Weight"]
ALGORITMOS = ["Regresion logistica", "Arbol de decision", "Random Forest"]


def cargar_modelado():
    """Lee la base procesada (la crea el script 01)."""
    df = pd.read_csv(PROC / "puno_modelado.csv", dtype={c: str for c in CAT})
    return df


def dividir(df):
    """Division ESTRATIFICADA 80/20: conserva la proporcion de cada clase."""
    X, y = df[NUM + CAT], df[OBJETIVO]
    return train_test_split(X, y, test_size=0.20, stratify=y, random_state=SEMILLA)


# --------------------------------------------------------- preprocesamiento
def _log1p_pos(x):
    """log(1+x) con negativos recortados a 0: reduce la asimetria de las medidas."""
    return np.log1p(np.clip(x, 0, None))


def crear_preprocesador(escalar):
    """Numericas: log1p -> imputar mediana (+ indicador de faltante) [-> estandarizar].
    Categoricas: imputar moda -> one-hot. Se ajusta SOLO con los datos de entrenamiento
    porque va dentro del pipeline."""
    from sklearn.pipeline import Pipeline as SkPipeline
    pasos_num = [("log", FunctionTransformer(_log1p_pos)),
                 ("imp", SimpleImputer(strategy="median", add_indicator=True))]
    if escalar:
        pasos_num.append(("esc", StandardScaler()))
    return ColumnTransformer([
        ("num", SkPipeline(pasos_num), NUM),
        ("cat", SkPipeline([("imp", SimpleImputer(strategy="most_frequent")),
                            ("ohe", OneHotEncoder(handle_unknown="ignore",
                                                  sparse_output=False))]), CAT),
    ])


# ------------------------------------------------------ modelos y balanceo
MUESTREADORES = {
    "Undersampling": lambda: RandomUnderSampler(random_state=SEMILLA),
    "Oversampling": lambda: RandomOverSampler(random_state=SEMILLA),
    "SMOTE": lambda: SMOTE(random_state=SEMILLA, k_neighbors=5),
}


def construir_modelo(algoritmo, metodo="Sin balanceo"):
    """Pipeline: preprocesar -> (remuestrear solo al ajustar) -> clasificar.
    Al estar dentro del pipeline, el remuestreo ocurre unicamente con los datos de
    entrenamiento (o de cada particion de entrenamiento en validacion cruzada)."""
    cw = "balanced" if metodo == "Class Weight" else None
    if algoritmo == "Regresion logistica":
        clf = LogisticRegression(max_iter=2000, class_weight=cw, random_state=SEMILLA)
    elif algoritmo == "Arbol de decision":
        clf = DecisionTreeClassifier(max_depth=8, min_samples_leaf=20,
                                     class_weight=cw, random_state=SEMILLA)
    else:
        clf = RandomForestClassifier(n_estimators=150, min_samples_leaf=5, n_jobs=2,
                                     class_weight=cw, random_state=SEMILLA)
    pasos = [("prep", crear_preprocesador(escalar=(algoritmo == "Regresion logistica")))]
    if metodo in MUESTREADORES:
        pasos.append(("muestreo", MUESTREADORES[metodo]()))
    pasos.append(("clf", clf))
    return Pipeline(pasos)


# ------------------------------------------------------------------ metricas
def evaluar(y_real, y_pred, y_prob):
    """Metricas pedidas. Precision, Recall y F1 son de la clase minoritaria (vende=1)."""
    tn, fp, fn, tp = confusion_matrix(y_real, y_pred).ravel()
    return {
        "Accuracy": accuracy_score(y_real, y_pred),
        "Precision": precision_score(y_real, y_pred, zero_division=0),
        "Recall": recall_score(y_real, y_pred, zero_division=0),
        "F1-score": f1_score(y_real, y_pred, zero_division=0),
        "F1 macro": f1_score(y_real, y_pred, average="macro", zero_division=0),
        "Balanced Accuracy": balanced_accuracy_score(y_real, y_pred),
        "PR-AUC": average_precision_score(y_real, y_prob),
        "ROC-AUC": roc_auc_score(y_real, y_prob),
        "TN": tn, "FP": fp, "FN": fn, "TP": tp,
    }
