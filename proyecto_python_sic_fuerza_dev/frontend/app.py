
"""Interfaz Streamlit para explorar los resultados socioeconómicos."""

from pathlib import Path

import pandas as pd
import streamlit as st
import plotly.express as px

from backend.gemini import responderConsulta

# CONFIGURACION

BASE_DIR = Path(__file__).resolve().parent.parent
SALIDA_DIR = BASE_DIR / "salida"

st.set_page_config(
    page_title="Panamá | Análisis socioeconómico",
    page_icon="📊",
    layout="wide"
)

# ESTILOS
 
st.markdown("""
<style>
    .block-container {
        padding-top: 2rem;
        padding-bottom: 3rem;
    }

    h1 {
        font-weight: 700;
    }

    [data-testid="stMetric"] {
        background-color: rgba(128,128,128,0.08);
        padding: 18px;
        border-radius: 12px;
    }
</style>
""", unsafe_allow_html=True)

# CARGAR ARCHIVOS

def cargar_csv(nombre):
    """Lee un CSV de la carpeta de resultados si el archivo existe."""

    ruta = SALIDA_DIR / nombre

    if ruta.exists():
        return pd.read_csv(ruta)

    return None


datos = cargar_csv("datos_normalizados.csv")
correlaciones = cargar_csv("correlaciones.csv")

ruta_conclusion = SALIDA_DIR / "conclusion_ia.md"

# ENCABEZADO

st.title("Panamá | Análisis socioeconómico")

st.write(
    "Exploración de la relación entre pobreza, educación "
    "y actividad económica en las provincias de Panamá."
)

st.divider()


# COMPROBAR ARCHIVOS

if datos is None or correlaciones is None:

    st.error(
        "No se encontraron los resultados. "
        "Ejecuta primero el backend."
    )

    st.stop()


# Convierte columnas numéricas y elimina filas incompletas antes de filtrar.
datos["anio"] = pd.to_numeric(
    datos["anio"],
    errors="coerce"
)

variables = [
    "pobreza porcentual",
    "ingresos empresariales",
    "matricula secundaria"
]

for columna in variables:
    datos[columna] = pd.to_numeric(
        datos[columna],
        errors="coerce"
    )

datos = datos.dropna(
    subset=["anio", "provincia"] + variables
)

datos["anio"] = datos["anio"].astype(int)

# FILTROS

st.sidebar.title("Filtros")

provincias = sorted(datos["provincia"].unique())

provincia_seleccionada = st.sidebar.selectbox(
    "Seleccionar provincia",
    ["Todas"] + provincias
)

anios = sorted(datos["anio"].unique())

rango_anios = st.sidebar.select_slider(
    "Periodo de análisis",
    options=anios,
    value=(anios[0], anios[-1])
)


# Mantiene una copia para aplicar los controles sin modificar la tabla cargada.
datos_filtrados = datos.copy()

datos_filtrados = datos_filtrados[
    (datos_filtrados["anio"] >= rango_anios[0]) &
    (datos_filtrados["anio"] <= rango_anios[1])
]

if provincia_seleccionada != "Todas":

    datos_filtrados = datos_filtrados[
        datos_filtrados["provincia"] == provincia_seleccionada
    ]


# INDICADORES

st.subheader("Resumen del análisis")

col1, col2, col3 = st.columns(3)

with col1:
    st.metric(
        "Observaciones",
        len(datos_filtrados)
    )

with col2:
    st.metric(
        "Provincias",
        datos_filtrados["provincia"].nunique()
    )

with col3:
    st.metric(
        "Periodo",
        f"{rango_anios[0]} - {rango_anios[1]}"
    )

st.caption(
    f"Filtros activos: {provincia_seleccionada} "
    f"| Periodo: {rango_anios[0]} - {rango_anios[1]}"
)

st.divider()

# PESTAÑAS

tab1, tab2, tab3, tab4 = st.tabs([
    "Indicadores",
    "Datos",
    "Correlaciones",
    "Consulta con Gemini"
])

# TAB 1: GRAFICOS

with tab1:

    st.subheader("Exploración de variables")

    if datos_filtrados.empty:

        st.warning("No hay datos para los filtros seleccionados.")

    else:

        col1, col2 = st.columns(2)

        with col1:

            grafico1 = px.scatter(
                datos_filtrados,
                x="pobreza porcentual",
                y="ingresos empresariales",
                color="provincia",
                hover_data=["anio"],
                title="Pobreza e ingresos empresariales",
                labels={
                    "pobreza porcentual": "Pobreza (%)",
                    "ingresos empresariales": "Ingresos empresariales",
                    "provincia": "Provincia"
                }
            )

            st.plotly_chart(
                grafico1,
                use_container_width=True
            )

        with col2:

            grafico2 = px.scatter(
                datos_filtrados,
                x="pobreza porcentual",
                y="matricula secundaria",
                color="provincia",
                hover_data=["anio"],
                title="Pobreza y matrícula secundaria",
                labels={
                    "pobreza porcentual": "Pobreza (%)",
                    "matricula secundaria": "Matrícula secundaria",
                    "provincia": "Provincia"
                }
            )

            st.plotly_chart(
                grafico2,
                use_container_width=True
            )

        st.divider()

        st.subheader("Evolución por año")

        evolucion = (
            # Resume cada indicador mediante el promedio de las filas por año.
            datos_filtrados
            .groupby("anio")[variables]
            .mean()
            .reset_index()
        )

        variable_elegida = st.selectbox(
            "Seleccionar indicador",
            variables,
            format_func=lambda x: {
                "pobreza porcentual": "Pobreza porcentual",
                "ingresos empresariales": "Ingresos empresariales",
                "matricula secundaria": "Matrícula secundaria"
            }[x]
        )

        grafico3 = px.line(
            evolucion,
            x="anio",
            y=variable_elegida,
            markers=True,
            title="Evolución del indicador seleccionado",
            labels={
                "anio": "Año",
                variable_elegida: variable_elegida
            }
        )

        st.plotly_chart(
            grafico3,
            use_container_width=True
        )

        st.caption(
            "La evolución representa el promedio de las provincias "
            "incluidas en los filtros. No representa un total nacional."
        )

        if provincia_seleccionada == "Todas":

            promedio = (
                datos_filtrados
                .groupby("provincia", as_index=False)
                ["pobreza porcentual"]
                .mean()
            )

            grafico4 = px.bar(
                promedio.sort_values(
                    "pobreza porcentual",
                    ascending=False
                ),
                x="provincia",
                y="pobreza porcentual",
                title="Promedio de pobreza por provincia",
                labels={
                    "provincia": "Provincia",
                    "pobreza porcentual": "Pobreza (%)"
                }
            )

            st.plotly_chart(
                grafico4,
                use_container_width=True
            )


# TAB 2: DATOS

with tab2:

    st.subheader("Datos utilizados en el análisis")

    st.dataframe(
        datos_filtrados,
        use_container_width=True,
        hide_index=True
    )

    st.download_button(
        "Descargar datos filtrados",
        data=datos_filtrados.to_csv(
            index=False
        ).encode("utf-8"),
        file_name="datos_filtrados.csv",
        mime="text/csv"
    )

# TAB 3: CORRELACIONES

with tab3:

    st.subheader("Correlaciones generales")

    st.dataframe(
        correlaciones,
        use_container_width=True,
        hide_index=True
    )

    st.info(
        "Estas correlaciones corresponden al conjunto general "
        "de observaciones, no se recalculan con los filtros "
        "de provincia y año."
    )

    # Esta matriz sí se calcula sobre los datos filtrados de la vista.
    matriz = datos_filtrados[variables].corr()

    grafico_matriz = px.imshow(
        matriz,
        text_auto=".2f",
        color_continuous_scale="RdBu",
        zmin=-1,
        zmax=1,
        title="Matriz de correlación de Pearson"
    )

    st.plotly_chart(
        grafico_matriz,
        use_container_width=True
    )

# TAB 4: GEMINI

with tab4:

    st.subheader("Asistente de análisis con Gemini")

    st.write(
        "Realiza preguntas sobre los datos utilizando "
        "el periodo y la provincia seleccionados."
    )

    if "historial" not in st.session_state:
        st.session_state.historial = []

    for mensaje in st.session_state.historial:

        with st.chat_message(mensaje["role"]):
            st.markdown(mensaje["content"])

    pregunta = st.chat_input(
        "Escribe tu pregunta sobre los datos..."
    )

    if pregunta:

        if datos_filtrados.empty:

            st.warning("No hay datos para consultar.")

        else:

            # La consulta combina los datos filtrados con correlaciones generales.
            st.session_state.historial.append({
                "role": "user",
                "content": pregunta
            })

            with st.chat_message("user"):
                st.markdown(pregunta)

            with st.chat_message("assistant"):

                with st.spinner("Gemini está analizando los datos..."):

                    try:

                        respuesta = responderConsulta(
                            pregunta,
                            datos_filtrados,
                            correlaciones
                        )

                        st.markdown(respuesta)

                        st.session_state.historial.append({
                            "role": "assistant",
                            "content": respuesta
                        })

                    except Exception as e:

                        st.error(
                            f"No se pudo consultar Gemini: {e}"
                        )

    if st.button("Limpiar conversación"):

        st.session_state.historial = []
        st.rerun()

# PIE DE PAGINA

st.divider()

st.caption(
    "Samsung Innovation Campus | "
    "Proyecto de análisis socioeconómico de Panamá"
)
