# Fase 5. Discusión e interpretación

Todos los números vienen de la ejecución de los scripts (`results/tables/`).

## 1. Qué problema se resolvió

Se predijo si un registro de cultivo en Puno vende (13,94 %) o no vende (86,06 %) su cosecha. La razón de desbalance es 6,17 : 1. Los datos son de la ENA (INEI), 2015–2025, sin 2020.

## 2. El modelo base engaña con la Accuracy

Random Forest sin balanceo tiene Accuracy 0,905, que parece muy buena. Pero detecta solo 843 de los 2 044 registros que sí venden (Recall 0,412). Un modelo que dijera siempre "no vende" tendría una Accuracy cercana a 0,86 sin detectar nada. Por eso el análisis se apoya en Recall, F1 macro, Balanced Accuracy y PR-AUC.

## 3. Resultados en prueba (Random Forest, n = 14 661)

| Método | Accuracy | Precision | Recall | F1 macro | Bal. Acc. | PR-AUC |
|---|---|---|---|---|---|---|
| Sin balanceo | .905 | .816 | .412 | .747 | .699 | .673 |
| Undersampling | .822 | .422 | .754 | .715 | .793 | .663 |
| Oversampling | .855 | .487 | .701 | .744 | .791 | .676 |
| SMOTE | .875 | .545 | .644 | .758 | .779 | .669 |
| Class Weight | .839 | .452 | .740 | .731 | .797 | .672 |

Validación cruzada de 5 particiones (F1 macro): SMOTE 0,761; Oversampling 0,750; Sin balanceo 0,741; Class Weight 0,736; Undersampling 0,717 (desviación ≤ 0,004).

## 4. Qué hizo cada técnica

- **Undersampling:** el mayor Recall (0,754), con la menor Precision (0,422). Además pierde información.
- **Oversampling:** intermedio (Recall 0,701, Precision 0,487) y la mayor PR-AUC (0,676), aunque con una diferencia mínima.
- **SMOTE:** conserva más Precision (0,545) con Recall 0,644. Tiene el mejor F1 macro en validación cruzada (0,761) y en prueba (0,758).
- **Class Weight:** no cambia los datos. Da la mayor Balanced Accuracy (0,797) con Recall 0,740.

## 5. Hallazgo central: balancear mueve el umbral, no mejora el ranking

Con todas las técnicas, el Recall sube y la Precision baja, pero la PR-AUC casi no cambia (0,663–0,676). Esto sugiere que el balanceo desplaza el punto de corte del clasificador (0,5 por defecto) más que mejorar su capacidad de distinguir entre clases. Es una interpretación consistente con las curvas, no una prueba causal. Se podría comprobar ajustando el umbral del modelo sin balancear.

## 6. El balanceo no siempre ayuda

- En regresión logística y árbol de decisión, el F1 macro baja con todos los métodos (de −0,030 a −0,055).
- En Random Forest solo SMOTE lo sube (+0,011 en prueba), una diferencia pequeña.
- Si el objetivo fuera solo maximizar el F1 macro, un Random Forest sin balancear ya es competitivo. El balanceo se justifica cuando importa más el Recall.

## 7. Contraste de hipótesis

- **H1:** se cumple para Recall y Balanced Accuracy en los tres modelos. Para F1 macro se cumple solo con Random Forest + SMOTE y Random Forest + Oversampling en validación cruzada.
- **H2:** se cumple (Accuracy 0,905 con Recall 0,412).
- **H3:** se cumple. En Random Forest el Recall sube entre +0,23 y +0,34 y la Precision baja entre −0,27 y −0,39.

## 8. Qué decisión tomaría cada usuario

- **Si perder un productor que sí vende es lo más costoso:** Class Weight o Undersampling.
- **Si se quiere equilibrio entre errores:** SMOTE. Los falsos negativos bajan de 1 201 a 727 y los falsos positivos suben de 190 a 1 100.
- **Si se quiere confiar en las predicciones positivas:** el modelo sin balancear (Precision 0,816).

## 9. Qué explica los datos

La venta depende mucho del cultivo y la región. La Selva vende en 65,9 % de los registros y la Sierra en 9,3 %. Coca (96,2 %), mandarina (69,3 %), naranjo (65,7 %) y plátano (58,5 %) venden mucho; alfalfa (2,05 %) y avena forrajera (5,74 %) casi no. La tasa también cambia entre años, de 7,07 % en 2023 a 23,15 % en 2022.

## 10. Limitaciones

- **Filas repetidas:** 26,6 % de las filas de prueba tienen una copia exacta en entrenamiento, porque no hay identificador de productor. Al evaluar solo las otras 10 755, los resultados no empeoran (RF + SMOTE: F1 macro 0,768).
- **Unidad de análisis:** cada fila es un cultivo en una parcela y año, no un productor.
- **Faltantes:** `meses_siembra_cosecha` tiene 13,01 % de faltantes; se imputó con la mediana y un indicador.
- **SMOTE con variables categóricas:** se aplica después de la codificación one-hot, así que puede generar valores intermedios inexistentes.
- **Un solo umbral y una sola partición:** umbral 0,5 y división 80/20 con semilla 42.
- **Hiperparámetros fijos**, no optimizados.
- **Alcance:** los resultados valen para Puno en esta base.

## 11. Posibles mejoras

Ajustar el umbral de decisión, optimizar hiperparámetros, probar SMOTE-NC o modelos de gradiente, y validar por año.

## 12. Conclusión

El desbalance de 6,17 : 1 hace que la Accuracy sea engañosa. Las técnicas de balanceo aumentan la detección de la clase minoritaria (Recall de 0,412 hasta 0,754 en Random Forest) a costa de Precision. Con el criterio F1 macro, el mejor resultado fue Random Forest + SMOTE; con Balanced Accuracy, Random Forest + Class Weight. La elección debe depender del costo relativo de cada error.
