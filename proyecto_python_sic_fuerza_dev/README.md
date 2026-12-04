# Fuerza Dev — Análisis de datos socioeconómicos de Panamá
**Grupo Fuerza Dev · Samsung Innovation Campus · Proyecto de Python**

## Integrantes
- Johana Vargas
- Moisés Magallón
- Juan Morales
- Oreb Gonzales (líder)

## Planteamiento del problema
La información socioeconómica permite conocer diferentes aspectos de la realidad de un país, como la pobreza, la actividad económica y la educación. Sin embargo, estos datos suelen encontrarse en diferentes fuentes y formatos, lo que dificulta organizarlos, compararlos e interpretar las posibles relaciones entre ellos.

Ante esta situación, Fuerza Dev propone desarrollar una herramienta que reúna y procese información socioeconómica de Panamá, permitiendo explorar los datos por provincia y año, analizar sus relaciones mediante métodos estadísticos y obtener conclusiones que faciliten su interpretación.

## Objetivos
Desarrollar una aplicación que permita organizar, analizar y visualizar datos socioeconómicos de Panamá, facilitando la identificación de posibles relaciones entre la pobreza, los ingresos empresariales y la matrícula de educación secundaria.

- Recopilar y organizar información socioeconómica de diferentes provincias del país.
- Limpiar y normalizar los conjuntos de datos para facilitar su integración.
- Aplicar métodos estadísticos para calcular correlaciones entre las variables seleccionadas.
- Representar los resultados mediante gráficos interactivos.
- Integrar inteligencia artificial para generar conclusiones y responder consultas relacionadas con los datos.

## Relación con la UNESCO
El proyecto busca contribuir al acceso y aprovechamiento de la información mediante herramientas tecnológicas que faciliten su comprensión.

A través del análisis de datos socioeconómicos, se busca promover el uso responsable de la información, apoyar el aprendizaje y generar una mejor comprensión de algunas condiciones económicas, educativas y sociales de Panamá.

## Resultado del proyecto
**Fuerza Dev** desarrolló una aplicación web interactiva que permite explorar y analizar información socioeconómica de Panamá.

El proyecto trabaja con tres conjuntos de datos: pobreza, ingresos empresariales y matrícula de educación secundaria. La información se organiza por provincia y año, permitiendo trabajar con 50 observaciones correspondientes a 10 provincias y 5 años disponibles: 2018, 2019, 2021, 2022 y 2023.

Al ingresar a la aplicación, el usuario encuentra un panel principal desde el que puede seleccionar provincias y períodos para explorar la información.

En la sección de indicadores se presentan datos generales del conjunto seleccionado. También se incluyen gráficos interactivos que permiten observar la relación entre la pobreza y los ingresos empresariales, así como entre la pobreza y la matrícula de educación secundaria.

En el apartado de análisis estadístico se muestran las correlaciones calculadas mediante los métodos de Pearson y Spearman, junto con sus respectivos valores p. Esto permite observar la dirección y la intensidad de las relaciones entre las variables.

Además, se incorpora una sección de inteligencia artificial mediante la API de Google Gemini. Esta permite generar conclusiones generales a partir de los resultados y realizar preguntas sobre los datos disponibles.

De esta manera, el usuario puede explorar la información, comparar variables y obtener explicaciones que faciliten la interpretación de los resultados.

Es importante considerar que las correlaciones muestran asociaciones entre variables, pero no demuestran que una de ellas sea la causa directa de los cambios en otra.

## Herramientas y archivos

Archivo o carpeta | Función

`backend/main.py` | Coordina la ejecución del procesamiento, análisis y generación de resultados.

`backend/normalizacion.py` | Lee, limpia, transforma e integra los conjuntos de datos originales.

`backend/analisis.py` | Realiza los cálculos estadísticos y obtiene las correlaciones entre las variables.

`backend/gemini.py` | Gestiona la conexión con Google Gemini para generar conclusiones y responder consultas.

`frontend/app.py` | Contiene la aplicación visual desarrollada con Streamlit.

`data/` | Almacena los archivos CSV originales utilizados en el análisis.

`salida/` | Guarda los datos normalizados, las correlaciones y los resultados generados.

`requirements.txt` | Contiene las bibliotecas necesarias para ejecutar el proyecto.

`.env` | Para configurar la clave de acceso a la API de Gemini.

`.gitignore` | Evita incluir archivos privados o innecesarios en el repositorio.

### Estructura del proyecto

```
proyecto_python_fuerza_dev/
│
├── backend/
│   ├── __init__.py
│   ├── normalizacion.py
│   ├── analisis.py
│   ├── gemini.py
│   └── main.py
│
├── frontend/
│   └── app.py
│
├── data/
│   ├── pobreza.csv
│   ├── comercio_provincia.csv
│   └── educacion_provincia.csv
│
├── salida/
│   ├── datos_normalizados.csv
│   ├── correlaciones.csv
│   ├── conclusion_ia.md
│   └── prompt.txt
│
├── .env
├── .gitignore
├── requirements.txt
└── README.md
```

## Fuentes de datos
Para desarrollar el proyecto se utilizaron conjuntos de datos relacionados con diferentes aspectos socioeconómicos de Panamá:

- **Pobreza:** información sobre los porcentajes de pobreza y pobreza extrema por provincia y año.
- **Actividad económica:** información sobre los ingresos empresariales por provincia y año.
- **Educación:** información sobre la matrícula de educación secundaria por provincia y año.
Los archivos originales se encuentran en la carpeta `data/` y se utilizan como entrada para los procesos de normalización y análisis.

**Fuentes de consulta:**

- Instituto Nacional de Estadística y Censo (INEC): [https://www.inec.gob.pa/](https://www.inec.gob.pa/)


## Herramientas y tecnologías utilizadas

Tecnología | Aplicación en el proyecto

Python | Lenguaje principal utilizado para desarrollar el proyecto.

Pandas | Lectura, limpieza, transformación e integración de datos.

SciPy | Cálculos estadísticos y análisis de correlaciones.

Streamlit | Desarrollo de la interfaz web interactiva.

Plotly | Creación de gráficos interactivos.

Google Gemini API | Generación de conclusiones y respuestas mediante inteligencia artificial.

python-dotenv | Lectura de las variables de entorno y configuración de la API.

Visual Studio Code | Entorno utilizado para desarrollar y organizar el código.

## Cómo ejecutar el proyecto

### Requisitos

- Python 3.11 o superior.
- Conexión a Internet para instalar las dependencias y utilizar Gemini.
- Una clave propia de Google Gemini API.

### Instalación

1. Descargar o clonar el repositorio.
2. Abrir la carpeta del proyecto en Visual Studio Code.
3. Crear un entorno virtual:

```
python -m venv .venv
```

1. Activar el entorno virtual:

```
.venv\Scripts\activate
```

1. Instalar las dependencias:

```
python -m pip install -r requirements.txt
```

### Configuración de Gemini
En el archivo `.env` en la carpeta principal del proyecto

Agregar la clave personal de Google Gemini:

```
GEMINI_API_KEY=Aqui_debes_colocar_tu_APIKEY
GEMINI_MODEL=gemini-3.5-flash-lite
```

### Ejecución
Primero, ejecutar el backend desde la carpeta principal:

```
python -m backend.main
```
Este proceso realiza la normalización, el análisis estadístico y la generación de resultados.

Después, iniciar la interfaz:

```
python -m streamlit run frontend/app.py
```
La aplicación estará disponible en el navegador, normalmente en:

`http://localhost:8501`

Para detener la aplicación, utilizar `Ctrl + C` en la terminal.

**Nota:** El procesamiento y la visualización de los datos pueden realizarse sin configurar Gemini, pero la generación de conclusiones y las consultas mediante inteligencia artificial requieren una clave API válida y conexión a Internet.
