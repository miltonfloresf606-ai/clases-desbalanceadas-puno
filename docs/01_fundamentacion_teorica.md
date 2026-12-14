# Fase 1. Fundamentación teórica

## 1. ¿Qué son las clases desbalanceadas?

Un problema de clasificación supervisada tiene clases desbalanceadas cuando las categorías de la variable objetivo no tienen una frecuencia parecida: una clase aparece muchísimo más que otra (He y García, 2009).

Se mide con la razón de desbalance (IR):

```
IR = n_mayoritaria / n_minoritaria
```

| IR | Nivel orientativo |
|---|---|
| ≈ 1 : 1 | Balanceado |
| 2 : 1 a 5 : 1 | Desbalance leve |
| 5 : 1 a 20 : 1 | Desbalance moderado |
| > 20 : 1 | Desbalance severo |

Estos rangos son una convención práctica, no una norma, y varían según el autor.

## 2. Clase mayoritaria y clase minoritaria

- **Clase mayoritaria (negativa):** la categoría con más observaciones. Suele ser el caso "normal".
- **Clase minoritaria (positiva):** la categoría con pocas observaciones. Suele ser la más importante para quien decide, porque es el evento raro y costoso (fraude, enfermedad, deserción, falla).

Se llama "positiva" a la clase de interés, aunque el evento sea malo.

## 3. ¿Por qué se producen?

- **Naturaleza del fenómeno:** los eventos raros son raros en la realidad.
- **Sesgo de muestreo o recolección:** algunos casos se registran menos que otros.
- **Costo de observar la clase minoritaria:** confirmar un caso puede exigir exámenes caros.
- **Definición de la variable objetivo:** al dicotomizar una variable continua con un umbral extremo, una categoría queda pequeña.
- **Filtrado y limpieza:** al eliminar registros incompletos puede desaparecer más de una clase que de otra.

## 4. ¿Cómo afectan al aprendizaje supervisado?

Casi todos los algoritmos minimizan un error global. Si el 95 % de los datos es de una clase, acertar esa clase reduce casi todo el error. El modelo aprende bien la clase mayoritaria y casi no "ve" la minoritaria.

## 5. Problemas en los algoritmos de clasificación

| Algoritmo | Efecto típico del desbalance |
|---|---|
| Regresión logística | Las probabilidades salen sesgadas hacia la mayoritaria; con umbral 0,5 casi nunca predice la clase rara. |
| Árbol de decisión | Las hojas quedan dominadas por la mayoritaria y la minoritaria queda en hojas muy pequeñas. |
| Random Forest | Cada árbol hereda el sesgo y el voto mayoritario lo refuerza. |
| k-NN | Los vecinos de un punto minoritario suelen ser mayoritarios. |
| Redes neuronales | Los gradientes provienen sobre todo de la mayoritaria. |

Otros problemas relacionados (Japkowicz y Stephen, 2002; Fernández et al., 2018):

- **Solapamiento de clases:** si las clases se mezclan en el espacio de variables, el problema se agrava.
- **Pocas muestras de la minoritaria:** es difícil generalizar a partir de pocos casos.
- **Subconjuntos pequeños (small disjuncts):** la minoritaria aparece en grupos pequeños y dispersos.

## 6. Sesgo hacia la clase mayoritaria

Es la tendencia del modelo a predecir casi siempre la clase mayoritaria porque eso minimiza el error global. El modelo puede parecer bueno en las métricas globales y ser inútil para detectar el evento que interesa.

## 7. ¿Por qué la exactitud (Accuracy) engaña?

```
Accuracy = (TP + TN) / (TP + TN + FP + FN)
```

Ejemplo hipotético (solo ilustrativo): 1 000 casos, 20 positivos (2 %). Un "modelo" que siempre responde "negativo":

- TN = 980, TP = 0, FP = 0, FN = 20
- Accuracy = 980 / 1 000 = 98 %
- Recall = 0 / 20 = 0 %

El modelo acierta el 98 % y no detecta ningún caso de interés.

### Métricas apropiadas (Brodersen et al., 2010; Saito y Rehmsmeier, 2015)

```
Precision          = TP / (TP + FP)
Recall             = TP / (TP + FN)
Especificidad      = TN / (TN + FP)
F1                 = 2 · Precision · Recall / (Precision + Recall)
F1 macro           = (F1_clase0 + F1_clase1) / 2
Balanced Accuracy  = (Recall + Especificidad) / 2
PR-AUC             = área bajo la curva Precision–Recall
```

- **F1 macro** da el mismo peso a cada clase.
- **Balanced Accuracy** es el promedio de la sensibilidad de cada clase.
- **PR-AUC** es preferible a ROC-AUC con desbalance fuerte, porque ROC-AUC puede verse optimista al estar dominada por los verdaderos negativos. Su línea base es la prevalencia de la clase positiva, no 0,5.

### Matriz de confusión

| | Predicho: Positivo | Predicho: Negativo |
|---|---|---|
| **Real: Positivo** | TP | FN |
| **Real: Negativo** | FP | TN |

## 8. Clasificación balanceada vs. desbalanceada

| Aspecto | Balanceada | Desbalanceada |
|---|---|---|
| Frecuencia de clases | Similar (≈ 50/50) | Muy distinta (p. ej., 95/5) |
| Métrica principal | Accuracy es aceptable | Recall, F1, F1 macro, Balanced Accuracy, PR-AUC |
| Riesgo | Bajo | Sesgo hacia la mayoritaria |
| Partición train/test | Aleatoria simple | Estratificada |
| Validación cruzada | K-Fold | Stratified K-Fold |
| Umbral de decisión | 0,5 suele funcionar | Conviene ajustarlo |
| Técnicas extra | No necesarias | Remuestreo, pesos de clase, costos |
| Costo del error | Similar entre clases | FN y FP suelen tener costos distintos |

## 9. Ejemplos de aplicación

| Sector | Problema | Clase minoritaria |
|---|---|---|
| Salud | Enfermedad poco frecuente, desnutrición grave | Paciente con la enfermedad |
| Agricultura | Plagas, pérdida de cosecha por helada | Parcela afectada |
| Economía | Fraude, impago, pobreza extrema | Fraude / impago / pobreza extrema |
| Energía | Fallas en equipos, pérdidas no técnicas | Falla / evento anómalo |

## 10. Técnicas de tratamiento

| Método | Idea | Ventaja | Limitación |
|---|---|---|---|
| Random Undersampling | Elimina al azar casos de la mayoritaria | Rápido | Pierde información |
| Random Oversampling | Duplica al azar casos de la minoritaria | No pierde datos | Riesgo de sobreajuste |
| SMOTE | Crea casos sintéticos interpolando entre vecinos minoritarios (Chawla et al., 2002) | Menos sobreajuste que duplicar | Puede generar ruido si hay solapamiento |
| Class Weight | Penaliza más el error en la minoritaria | No altera los datos | Depende del algoritmo |

Todas se aplican solo sobre el entrenamiento, nunca sobre el conjunto de prueba, para evitar fuga de información (Lemaître et al., 2017).

## Referencias

- Brodersen, K. H., Ong, C. S., Stephan, K. E., y Buhmann, J. M. (2010). The balanced accuracy and its posterior distribution. *Proceedings of the 20th International Conference on Pattern Recognition (ICPR)*, 3121–3124.
- Chawla, N. V., Bowyer, K. W., Hall, L. O., y Kegelmeyer, W. P. (2002). SMOTE: Synthetic Minority Over-sampling Technique. *Journal of Artificial Intelligence Research, 16*, 321–357.
- Fernández, A., García, S., Galar, M., Prati, R. C., Krawczyk, B., y Herrera, F. (2018). *Learning from Imbalanced Data Sets*. Springer.
- He, H., y García, E. A. (2009). Learning from imbalanced data. *IEEE Transactions on Knowledge and Data Engineering, 21*(9), 1263–1284.
- Japkowicz, N., y Stephen, S. (2002). The class imbalance problem: A systematic study. *Intelligent Data Analysis, 6*(5), 429–449.
- Lemaître, G., Nogueira, F., y Aridas, C. K. (2017). Imbalanced-learn: A Python toolbox to tackle the curse of imbalanced datasets in machine learning. *Journal of Machine Learning Research, 18*(17), 1–5.
- Saito, T., y Rehmsmeier, M. (2015). The precision-recall plot is more informative than the ROC plot when evaluating binary classifiers on imbalanced datasets. *PLoS ONE, 10*(3), e0118432.
