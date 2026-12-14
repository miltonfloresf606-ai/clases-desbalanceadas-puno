# Fase 3. Formulación del problema de investigación

## 1. Título

Predicción de la comercialización de cultivos en la región Puno con clases desbalanceadas: comparación de técnicas de balanceo con datos de la ENA 2015–2025

## 2. Problemática

En Puno gran parte de la producción agrícola se destina al autoconsumo, a la semilla y al forraje, y solo una parte llega al mercado. En la base de modelado (73 304 registros de cultivo, 2015–2025), solo el 13,94 % declara alguna venta. Saber qué cultivos y parcelas se comercializan ayuda a orientar apoyo técnico, acceso a mercados y asociatividad hacia los productores que hoy no venden.

Un modelo que clasifique si un cultivo se vende o no enfrenta un desbalance de 6,17 : 1.

## 3. Pregunta de investigación

¿En qué medida las técnicas de tratamiento de clases desbalanceadas (undersampling, oversampling, SMOTE y ponderación de clases) mejoran la identificación de los cultivos que se comercializan en Puno, frente a un modelo sin balanceo, usando características productivas y del terreno de la ENA?

## 4. Objetivo general

Evaluar el efecto de las técnicas de tratamiento del desbalance de clases sobre el rendimiento de modelos de clasificación supervisada que predicen la comercialización de cultivos en Puno, usando datos reales de la ENA 2015–2025.

## 5. Objetivos específicos

1. Medir el grado de desbalance entre cultivos que se venden y cultivos que no se venden en Puno.
2. Entrenar modelos base (regresión logística, árbol de decisión y Random Forest) sin balanceo y evaluar su desempeño sobre la clase minoritaria.
3. Aplicar Random Undersampling, Random Oversampling, SMOTE y Class Weight, solo sobre los datos de entrenamiento.
4. Comparar los métodos con Accuracy, Precision, Recall, F1, F1 macro, Balanced Accuracy y PR-AUC.
5. Identificar el método más apropiado para detectar cultivos comercializados y discutir sus limitaciones.

## 6. Hipótesis de trabajo

- **H1 (principal):** los modelos con tratamiento del desbalance obtienen mayor Recall, F1 macro y Balanced Accuracy en la clase "vende" que el modelo sin balanceo.
- **H2:** el modelo sin balanceo tiene una Accuracy alta y un Recall bajo en la clase minoritaria.
- **H3:** el aumento de Recall con las técnicas de balanceo viene acompañado de una reducción de Precision.

Cada hipótesis se contrasta con los resultados de la ejecución (ver `docs/05_discusion.md`).

## 7. Variable dependiente

`vende` (binaria):

- 1 = el registro declara cantidad vendida > 0 (clase minoritaria, 10 218 registros, 13,94 %).
- 0 = no declara venta (clase mayoritaria, 63 086 registros, 86,06 %).

## 8. Variables independientes

| Variable | Tipo | Nota |
|---|---|---|
| Cultivo | Categórica | Cultivos poco frecuentes agrupados en "otros" |
| Superficie cosechada (ha) | Numérica | Distribución sesgada |
| Superficie sembrada (ha) | Numérica | Muchos faltantes o ceros |
| Producción (kg) | Numérica | |
| Rendimiento (kg/ha) | Numérica | |
| Meses de siembra a cosecha | Numérica | 13,01 % de faltantes; imputados con la mediana y un indicador |
| Número de cosechas | Numérica | Casi constante en 1 |
| Tipo de cultivo | Categórica | Código INEI |
| Régimen de tenencia | Categórica | Código INEI |
| Fuente de agua | Categórica | Código INEI |
| Año | Categórica | |

**Excluidas por fuga de información:** cantidad vendida, precio por unidad, valor de la venta, precio por kg, consumo del hogar, valor del consumo, semilla, alimento para animales, y las marcas y votos de anomalía. También unidad de medida y equivalencia en kg.

## 9. Justificación del enfoque de clases desbalanceadas

- La clase de interés (cultivo que se vende) es minoritaria: 13,94 %.
- Un modelo que prediga siempre "no vende" alcanzaría una Accuracy cercana al 86 % con Recall igual a cero.
- El evento de interés es el menos frecuente y su detección tiene valor para la decisión pública.
- La muestra es grande (73 304 registros tras quitar 5 844 duplicados exactos), lo que permite comparar técnicas.
