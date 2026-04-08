import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from numba import njit

st.set_page_config(
    page_title="Análisis Estadístico",
    page_icon="📊",
    layout="wide"
)

st.title("📊 Análisis Estadístico Profesional")
st.markdown("---")


@njit
def calcular_varianza(datos):
    n = len(datos)
    media = np.mean(datos)
    suma = 0.0
    for i in range(n):
        suma += (datos[i] - media) ** 2
    return suma / n


@njit
def calcular_desviacion(datos):
    return np.sqrt(calcular_varianza(datos))


st.sidebar.header("⚙ Tipo de entrada")

tipo_entrada = st.sidebar.radio(
    "Selecciona cómo deseas ingresar los datos:",
    ["✍ Escribir datos manualmente", "📁 Subir archivo CSV/Excel"]
)

datos = None
columna = None

if tipo_entrada == "✍ Escribir datos manualmente":

    st.subheader("✍ Ingreso Manual de Datos")

    texto_datos = st.text_area(
        "Escribe los números separados por comas:",
        height=150,
        placeholder="Ejemplo: 10, 20, 30, 15, 25"
    )

    boton = st.button("📊 Calcular")

    if boton:

        if texto_datos.strip() == "":
            st.warning("⚠ Debes escribir al menos un número.")
        else:
            try:
                lista = [float(x.strip()) for x in texto_datos.split(",")]
                datos = np.array(lista)
                columna = "Datos"

            except:
                st.error("⚠ Solo se permiten números separados por comas.")

else:

    archivo = st.sidebar.file_uploader(
        "Sube un archivo CSV o Excel",
        type=["csv", "xlsx"]
    )

    if archivo is not None:

        if archivo.name.endswith(".csv"):
            df = pd.read_csv(archivo, sep=None, engine="python")
        else:
            df = pd.read_excel(archivo)

        st.subheader("📄 Vista previa de los datos")
        st.dataframe(df, use_container_width=True)

        columnas_numericas = df.select_dtypes(include=['int64', 'float64']).columns

        if len(columnas_numericas) > 0:

            columna = st.selectbox(
                "📌 Selecciona una columna numérica",
                columnas_numericas
            )

            datos = df[columna].dropna().to_numpy()

        else:
            st.warning("⚠ El archivo no contiene columnas numéricas.")

if datos is not None and len(datos) > 0:

    st.markdown("---")
    st.subheader("📊 Tabla de Frecuencia")

    valores, frecuencias = np.unique(datos, return_counts=True)

    tabla_freq = pd.DataFrame({
        columna: valores,
        "fi": frecuencias
    })

    n = len(datos)

    tabla_freq["hi"] = tabla_freq["fi"] / n
    tabla_freq["Fi"] = tabla_freq["fi"].cumsum()
    tabla_freq["Hi"] = tabla_freq["hi"].cumsum()

    st.dataframe(tabla_freq, use_container_width=True)

    st.write(f"Total de datos (n): {n}")

    media = np.mean(datos)
    mediana = np.median(datos)

    max_frecuencia = np.max(frecuencias)
    modas = valores[frecuencias == max_frecuencia]

    if max_frecuencia == 1:
        moda = "No hay moda"
    elif len(modas) == 1:
        moda = modas[0]
    else:
        moda = ", ".join(map(str, modas))

    varianza = calcular_varianza(datos)
    desviacion = calcular_desviacion(datos)

    st.markdown("### 📌 Medidas Estadísticas")

    col1, col2, col3 = st.columns(3)
    col1.metric("Media", round(media, 4))
    col2.metric("Mediana", round(mediana, 4))
    col3.metric("Moda", moda)

    col4, col5 = st.columns(2)
    col4.metric("Varianza", round(varianza, 4))
    col5.metric("Desviación Estándar", round(desviacion, 4))

    st.subheader("📉 Visualización")

    tipo_grafico = st.selectbox(
        "Selecciona el gráfico:",
        ["Ninguno", "Histograma", "Gráfico de Barras", "Boxplot"]
    )

    if tipo_grafico == "Histograma":
        fig, ax = plt.subplots()
        ax.hist(datos, bins=10)
        ax.set_title("Histograma")
        ax.set_xlabel(columna)
        ax.set_ylabel("Frecuencia")
        st.pyplot(fig)

    elif tipo_grafico == "Gráfico de Barras":
        fig, ax = plt.subplots()
        ax.bar(valores, frecuencias)
        ax.set_title("Gráfico de Barras")
        ax.set_xlabel(columna)
        ax.set_ylabel("fi")
        st.pyplot(fig)

    elif tipo_grafico == "Boxplot":
        fig, ax = plt.subplots()
        ax.boxplot(datos)
        ax.set_title("Diagrama de Caja")
        st.pyplot(fig)

else:
    if tipo_entrada == "📁 Subir archivo CSV/Excel":
        st.info("👈 Sube un archivo y selecciona una columna para comenzar.")

