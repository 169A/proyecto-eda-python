# Análisis exploratorio de campañas de marketing bancario

Proyecto final del módulo **"Python for data"** · Máster en Data & Analytics (thePower).

## 1. Propósito

Un banco portugués lanzó campañas de marketing telefónico para que sus clientes contrataran un
**depósito a plazo**. Este proyecto analiza los datos de esas campañas para responder a una pregunta:

> **¿Qué perfil de cliente, qué forma de contacto y qué contexto económico se asocian a una mayor
> contratación, y qué debería hacer el banco en próximas campañas?**

Todo el análisis se ha hecho con Python y pandas, y cada cifra de este documento sale del código de
los notebooks.

## 2. Datos

| Archivo | Contenido | Tamaño en bruto |
|---|---|---|
| `data/raw/bank-additional.csv` | Un registro por contacto de campaña: perfil del cliente, datos de la llamada, contexto económico y resultado (`y`) | 43.000 filas × 24 columnas |
| `data/raw/customer-details.xlsx` | Datos del cliente (ingresos, hijos, fecha de alta, visitas web), con una hoja por año de alta (2012, 2013 y 2014) | 43.170 filas en 3 hojas |

Datos transformados (`data/processed/`):

- `bank_clientes_limpio.csv`: dataset final limpio y unido (41.032 filas × 38 columnas).
- `clientes_unificado.csv`: las 3 hojas del Excel unidas, con el año de origen.
- `resumen_hallazgos.csv`: tabla con las cifras clave del informe.

## 3. Estructura del repositorio

```
├── README.md
├── requirements.txt
├── .gitignore
├── data/
│   ├── raw/                  # datos originales, sin tocar
│   └── processed/            # datos limpios y unidos
├── notebooks/
│   ├── 01_limpieza.ipynb                 # exploración, limpieza, unión y variables nuevas
│   └── 02_analisis_visualizacion.ipynb   # análisis descriptivo, 12 gráficos y conclusiones
├── src/
│   └── utils.py              # funciones reutilizables (carga, limpieza, tasas, gráficos)
└── images/                   # gráficos exportados por el notebook 02
```

## 4. Instalación y ejecución

Requisitos: Python 3.10 o superior y Visual Studio Code con la extensión de Jupyter.

```bash
git clone https://github.com/<usuario>/proyecto-eda-python.git
cd proyecto-eda-python
python3 -m venv .venv
source .venv/bin/activate          # en Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

Después, abre la carpeta en VS Code, selecciona el entorno `.venv` como kernel y ejecuta en orden:

1. `notebooks/01_limpieza.ipynb`: genera los archivos de `data/processed/`.
2. `notebooks/02_analisis_visualizacion.ipynb`: genera las tablas y los gráficos de `images/`.

También desde la terminal:

```bash
cd notebooks
jupyter nbconvert --to notebook --execute --inplace 01_limpieza.ipynb
jupyter nbconvert --to notebook --execute --inplace 02_analisis_visualizacion.ipynb
```

Las rutas son relativas (`pathlib`), así que el proyecto funciona en cualquier equipo.

## 5. Pasos seguidos

1. **Exploración inicial:** dimensiones, tipos, nulos, duplicados, valores únicos y rangos de ambos archivos.
2. **Limpieza del CSV:** duplicados, tipos, separadores decimales, fechas, categorías, nulos, centinelas y atípicos.
3. **Unión de las 3 hojas del Excel** con `pd.concat`, conservando el año de alta de cada hoja.
4. **Merge de ambos datasets** por `id_` ↔ `ID`, tras comprobar que las claves son únicas y compatibles.
5. **Variables nuevas:** grupo de edad, hijos totales, tramo de ingresos, antigüedad, contacto previo, tramos de contactos y de empleo, y duración en minutos.
6. **Análisis descriptivo:** estadísticos, tasa de contratación por segmento (siempre con `n`) y correlaciones.
7. **Visualización:** 12 gráficos, cada uno con una pregunta y su interpretación.
8. **Control de confusión:** se repiten los efectos principales dentro de cada contexto económico.

## 6. Decisiones de limpieza

| Problema detectado | Decisión | Motivo |
|---|---|---|
| **1.968 filas duplicadas**: mismo índice original y mismas 20 variables; solo cambian `id_`, `date` y coordenadas | Eliminadas (43.000 → 41.032) | Son la misma llamada repetida; mantenerlas la contaría dos veces |
| Columna índice sobrante `Unnamed: 0` en los dos archivos | Eliminada tras usarla para detectar duplicados | No aporta información |
| **Separadores decimales mezclados**: `cons.price.idx`, `cons.conf.idx`, `euribor3m` y `nr.employed` con coma; el resto con punto | Conversión a número columna a columna | Con `decimal=","` global se rompían las columnas con punto |
| `date` como texto con mes en español (`"2-agosto-2019"`) | Conversión a fecha con un diccionario de meses | Hace posible el análisis temporal; 233 fechas nulas quedan como `NaT` |
| Faltan `contact_month` y `contact_year`, que sí aparecen en la descripción | Creadas a partir de `date` | **Los datos contradicen la descripción** |
| `latitude` y `longitude` sin documentar, con coordenadas de EE. UU. | Eliminadas | Incoherentes con un banco portugués e irrelevantes para la pregunta |
| Mayúsculas en `marital` y `poutcome`; códigos en `education` | Minúsculas y etiquetas legibles | Categorías homogéneas |
| Nulos en `job` (0,8 %), `marital` (0,2 %) y `education` (4,2 %) | Categoría `desconocido`, **sin imputar** | Equivalen al *unknown* original; imputar la moda inventaría perfiles |
| `age` con un 12 % de nulos | Se dejan como NaN y aparecen como `desconocido` en los grupos | Su tasa (11,4 %) es igual a la media: no hay sesgo aparente, e imputar alteraría la distribución |
| `cons.price.idx` con 431 nulos | **Reconstruido** con la correspondencia exacta (`emp.var.rate`, `cons.conf.idx`) → IPC | Cada combinación tiene un solo IPC (verificado), así que no es una estimación |
| `euribor3m` con un 21 % de nulos | **No imputado** | No se puede reconstruir sin error; se usa `nr.employed` (r = 0,95), que está completo |
| `pdays = 999` (centinela de "sin contacto previo") | Pasa a NaN y se crea `contacto_previo` | 999 no es un número de días: distorsionaría medias y correlaciones |
| `default`: 21 % de nulos y solo 3 "sí" | Se mantiene, pero no se usa para conclusiones | Variable casi constante |
| Atípicos: `duration` hasta 4.918 s, `campaign` hasta 56, edades de 17 y 98 años | **Se conservan** y los valores altos se agrupan en tramos ("6+") | Son plausibles y no hay indicios de error de captura |
| `y` en texto y desbalanceada (11,3 % de "yes") | Pasa a 0/1 y se comparan **tasas**, no recuentos | Los recuentos favorecerían siempre a los grupos grandes |

**Unión de datasets.** Las dos claves son únicas, sin nulos y con el mismo formato (UUID de 36
caracteres). Se usa un **left join desde la tabla de campañas**, porque la unidad de análisis es el
contacto (lo que tiene `y`), con `validate="one_to_one"` para garantizar que no se multiplican filas.
Coinciden el **100 % de los 41.032 contactos**. Quedan fuera 2.138 clientes del Excel sin contacto en
la campaña: 1.968 correspondían a duplicados eliminados y 170 nunca aparecen en el CSV.

## 7. Informe: principales hallazgos

Tasa global de contratación: **11,26 %** (4.622 de 41.032 contactos).

### 7.1 El contexto económico es el factor con mayor efecto

![Contexto económico](images/08_contexto_economico.png)

| Nivel de empleo (`nr_employed`) | n | Tasa |
|---|---|---|
| Bajo (< 5.050) | 3.301 | **48,9 %** |
| Medio (5.050-5.150) | 10.176 | 16,6 % |
| Alto (> 5.150) | 27.555 | 4,8 % |

La contratación es 10 veces mayor con empleo bajo que con empleo alto. Lo mismo ocurre con el
euríbor: 45,4 % por debajo del 1 % frente al 4,8 % por encima del 4,5 %. Los cuatro indicadores
macro están muy correlacionados entre sí (r entre 0,91 y 0,97) y miden el mismo ciclo económico.
**El 67 % de las llamadas se hizo en el contexto menos favorable.**

### 7.2 Haber contratado antes es la mejor señal sobre el cliente

![Campaña anterior y canal](images/06_campania_anterior_canal.png)

- Éxito en la campaña anterior: **65,2 %** (n = 1.372), casi 6 veces la media.
- Fracaso previo: 14,2 % (n = 4.242). Sin contacto previo: 8,8 % (n = 35.418).

Ojo con la **paradoja de Simpson**: en el dato global, un fracaso previo parece mejor que no haber
sido contactado nunca, pero **dentro de cada nivel de empleo es peor** (35,4 % frente a 41,1 %;
10,2 % frente a 17,0 %; 3,2 % frente a 4,8 %). La ventaja aparente se debe a que los clientes con
contacto previo se concentran en los periodos de empleo bajo.

### 7.3 El móvil funciona mejor que el fijo, también a igualdad de contexto

Móvil: **14,7 %** (n = 26.108). Fijo: **5,2 %** (n = 14.924). Parte de la diferencia se debe a que el
móvil se usó más en los buenos momentos, pero la ventaja **se mantiene en los tres tramos de
empleo** (52,7 % frente a 29,7 %; 17,0 % frente a 11,0 %; 5,7 % frente a 3,9 %).

![Control por contexto](images/09_control_contexto.png)

### 7.4 Insistir no compensa

![Número de contactos](images/05_numero_contactos.png)

La tasa baja con cada llamada adicional: **13,0 %** con 1 contacto (n = 17.563), 9,4 % con 4 y
**5,5 %** a partir de 6 (n = 3.377). Puede haber causalidad inversa (a quien contrata pronto ya no se
le vuelve a llamar), pero en cualquier caso las llamadas a partir de la 4.ª rinden por debajo de la media.

### 7.5 Perfil: extremos de edad, estudiantes y jubilados

![Edad y estado civil](images/03_tasa_edad_estado_civil.png)

- Edad en forma de U: < 25 años **23,6 %** (n = 948) y 65+ **46,5 %** (n = 591), frente a ≈ 8,7 % entre los 35 y los 54.
- Profesión: estudiantes **31,6 %** (n = 868) y jubilados **25,3 %** (n = 1.718); *blue-collar* 6,9 % (n = 9.216).
- Educación universitaria 13,7 % frente a ≈ 8 % con educación básica de 6 o 9 años.

Parte de esta ventaja se debe al momento del contacto: el 66 % de los mayores de 65 se llamó con
empleo bajo. Aun así, a igualdad de contexto el patrón se mantiene: con empleo medio, 65+ contrata un
34,0 % y < 25 un 24,6 %, frente al 11,9 % del grupo de 35-44.

### 7.6 Los datos del Excel no explican la contratación

![Datos del Excel](images/10_datos_excel.png)

Ingresos, número de hijos y visitas web tienen **correlación ≈ 0** con `y`, y todas las tasas por
tramo quedan entre el 10,9 % y el 11,6 %. El año de alta sí parece importar (2014: 24,9 %; 2012:
4,6 %), pero es **confusión**: el 100 % de los clientes de 2012 se contactó con empleo alto. No es la
antigüedad, es el momento económico.

### 7.7 Duración de la llamada (solo descriptiva)

Las llamadas con contratación duran mucho más (mediana 7,5 min frente a 2,7 min; r = 0,41), pero la
duración solo se conoce al colgar. **No sirve para decidir a quién llamar**: indica que, cuando hay
interés, merece la pena dedicarle tiempo a la conversación.

### 7.8 La fecha no es fiable

![Evolución temporal](images/07_evolucion_temporal.png)

Según `date`, la tasa es plana (10,2 %-12,4 % por mes), pero el reparto de los indicadores
económicos es **idéntico en todos los años (2015-2019)**, algo imposible con fechas reales. La
columna parece asignada al azar, así que no se extraen conclusiones de estacionalidad.

Matriz de correlación completa: [`images/12_matriz_correlacion.png`](images/12_matriz_correlacion.png).

## 8. Conclusiones

1. **Cuándo** se llama importa más que **a quién**: el contexto económico es la variable con mayor efecto.
2. Un **éxito previo** es la mejor señal individual; un fracaso previo no es una buena señal.
3. El **móvil** supera al fijo incluso a igualdad de contexto.
4. **Más llamadas no significan más ventas**: la tasa cae de forma sostenida con la insistencia.
5. Jóvenes, mayores de 65, estudiantes y jubilados son los segmentos más receptivos.
6. Ingresos, hijos y visitas web no ayudan a segmentar en estos datos.

## 9. Recomendaciones para el banco

1. **Priorizar a los clientes que ya contrataron** en campañas anteriores (65 % de conversión).
2. **Concentrar el esfuerzo cuando el contexto es favorable** (empleo bajo y tipos bajos, cuando el depósito resulta más atractivo) y reducir el volumen de llamadas en contextos desfavorables.
3. **Usar el móvil como canal principal** y reservar el fijo para quien no tenga móvil.
4. **Limitar los intentos por cliente a 3 o 4** y redirigir esas llamadas a clientes nuevos o de mayor potencial.
5. **Crear campañas específicas** para mayores de 55 y jubilados (ahorro y seguridad) y para jóvenes y estudiantes (primer producto de ahorro).
6. **No dar por perdido al cliente que dijo no**, pero no tratarlo como prioritario: a igualdad de contexto convierte menos que uno nuevo.
7. **Formar al equipo comercial** para alargar las conversaciones con interés (la duración se asocia a contratar, aunque no la cause).
8. **Mejorar la calidad de los datos**: fechas reales, ingresos verificados y menos nulos en `euribor3m`, `age` y `default`.

Estas recomendaciones se basan en **asociaciones**, no en relaciones causales demostradas. Lo ideal
sería validarlas con pruebas A/B (por ejemplo, limitar a 3 llamadas a un grupo de control).

## 10. Limitaciones

- **Datos observacionales**: no permiten afirmar causalidad. El contexto económico confunde varios efectos (canal, edad, campaña anterior, año de alta); se ha controlado por tramos, pero puede haber otros factores no observados.
- **Indicios de datos sintéticos o desalineados**: `date` no encaja con los indicadores económicos; `latitude` y `longitude` son de EE. UU.; las variables del Excel tienen distribuciones uniformes y ninguna relación con nada.
- **Nulos no imputados**: `euribor3m` (21 %), `age` (11 %) y `default` (21 %) reducen la muestra en los análisis que los usan.
- **Grupos pequeños**: algunas categorías (sin estudios, n = 18; estado civil desconocido, n = 80; 65+ con empleo alto, n = 0) no permiten conclusiones.
- **`duration`** solo es útil para describir, no para planificar.
- **Sin modelos predictivos**: por el alcance del módulo no se usa machine learning; un modelo permitiría medir el efecto de cada variable controlando el resto.

## 11. Dónde se cumple cada criterio de evaluación

| Criterio | Dónde |
|---|---|
| 1. Limpieza y transformación | `01_limpieza.ipynb`, secciones 2-3 (tabla de problemas, duplicados, tipos, decimales, fechas, nulos, centinelas, atípicos) · README §6 |
| 2. Conceptos de Python | `src/utils.py` (funciones con docstring, diccionario `MESES_ES`, listas de columnas, `pathlib`, lectura y escritura de archivos) · comprensiones de diccionario y de lista en `02` §1.4 y en `01` |
| 3. Análisis descriptivo | `02_analisis_visualizacion.ipynb` §1 (media, mediana, desviación, CV, asimetría, tasas por segmento, correlaciones) |
| 4. Visualización | `02` §2: 12 gráficos con matplotlib y seaborn, con título, ejes, unidades e interpretación · `images/` |
| 5. Uso eficiente de pandas | `merge` con `validate`, `concat` de hojas, `groupby` + `agg`, `crosstab`, `cut`/`qcut`, `assign`, filtrado booleano, `map` |
| 6. Optimización | Funciones reutilizables (`tasa_por_segmento`, `grafico_tasa`) sin código repetido, operaciones vectorizadas (sin recorrer filas) y comprensiones |
| 7. Informe explicativo | Interpretaciones bajo cada gráfico en `02` y README §7-10 |
| 8. README | Este documento |
