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


# ==============================
# FUNCIONES ESTADÍSTICAS
# ==============================

@njit
def calcular_media(datos):
    return np.mean(datos)


@njit
def calcular_mediana(datos):
    datos = np.sort(datos)
    n = len(datos)

    if n % 2 == 0:
        return (datos[n//2 - 1] + datos[n//2]) / 2
    else:
        return datos[n//2]


def calcular_moda(datos):

    valores, frecuencias = np.unique(datos, return_counts=True)

    max_f = np.max(frecuencias)

    modas = valores[frecuencias == max_f]

    if max_f == 1:
        return "No hay moda"
    elif len(modas) == 1:
        return modas[0]
    else:
        return ", ".join(map(str, modas))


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


# ==============================
# TABLA FRECUENCIA NO AGRUPADA
# ==============================

def tabla_no_agrupada(datos, columna):

    valores, frecuencias = np.unique(datos, return_counts=True)

    n = len(datos)

    tabla = pd.DataFrame({
        columna: valores,
        "fi": frecuencias
    })

    tabla["hi"] = tabla["fi"] / n
    tabla["Fi"] = tabla["fi"].cumsum()
    tabla["Hi"] = tabla["hi"].cumsum()

    return tabla, valores, frecuencias


# ==============================
# TABLA FRECUENCIA AGRUPADA
# ==============================

def tabla_agrupada(datos):

    n = len(datos)

    xmin = np.min(datos)
    xmax = np.max(datos)

    rango = xmax - xmin

    k = int(np.round(1 + 3.322 * np.log10(n)))

    amplitud = int(np.ceil(rango / k))

    intervalos = []
    marcas = []
    frecuencias = []

    limite_inferior = xmin

    for i in range(k):

        limite_superior = limite_inferior + amplitud

        intervalos.append(f"{limite_inferior} - {limite_superior}")

        marca = (limite_inferior + limite_superior) / 2
        marcas.append(marca)

        conteo = np.sum((datos >= limite_inferior) & (datos < limite_superior))
        frecuencias.append(conteo)

        limite_inferior = limite_superior

    tabla = pd.DataFrame({
        "Intervalo": intervalos,
        "Marca de clase": marcas,
        "fi": frecuencias
    })

    tabla["hi"] = tabla["fi"] / n
    tabla["Fi"] = tabla["fi"].cumsum()
    tabla["Hi"] = tabla["hi"].cumsum()

    return tabla, rango, k, amplitud


# ==============================
# SIDEBAR
# ==============================

st.sidebar.header("⚙ Tipo de entrada")

tipo_entrada = st.sidebar.radio(
    "Selecciona cómo deseas ingresar los datos:",
    ["✍ Escribir datos manualmente", "📁 Subir archivo CSV/Excel"]
)

datos = None
columna = None


# ==============================
# ENTRADA MANUAL
# ==============================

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
                lista = [int(x.strip()) for x in texto_datos.split(",")]
                datos = np.array(lista, dtype=int)
                columna = "Datos"

            except:
                st.error("⚠ Solo se permiten números separados por comas.")


# ==============================
# SUBIR ARCHIVO
# ==============================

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

            datos = df[columna].dropna().astype(int).to_numpy()

        else:
            st.warning("⚠ El archivo no contiene columnas numéricas.")


# ==============================
# ANALISIS
# ==============================

if datos is not None and len(datos) > 0:

    st.markdown("---")

    n = len(datos)

    if n <= 30:

        st.subheader("📊 Tabla de Frecuencia (Datos No Agrupados)")

        tabla, valores, frecuencias = tabla_no_agrupada(datos, columna)

        st.dataframe(tabla, use_container_width=True)

    else:

        st.subheader("📊 Tabla de Frecuencia (Datos Agrupados)")

        tabla, rango, k, amplitud = tabla_agrupada(datos)

        st.write(f"Rango: {rango}")
        st.write(f"Número de clases (Sturges): {k}")
        st.write(f"Amplitud de clase: {amplitud}")

        st.dataframe(tabla, use_container_width=True)

        valores = tabla["Marca de clase"]
        frecuencias = tabla["fi"]

    st.write(f"Total de datos (n): {n}")

    # ==============================
    # MEDIDAS ESTADISTICAS
    # ==============================

    media = calcular_media(datos)
    mediana = calcular_mediana(datos)
    moda = calcular_moda(datos)
    varianza = calcular_varianza(datos)
    desviacion = calcular_desviacion(datos)

    st.markdown("### 📌 Medidas Estadísticas")

    col1, col2, col3 = st.columns(3)
    col1.metric("Media", int(media))
    col2.metric("Mediana", int(mediana))
    col3.metric("Moda", moda)

    col4, col5 = st.columns(2)
    col4.metric("Varianza", int(varianza))
    col5.metric("Desviación Estándar", int(desviacion))

    
else:

    if tipo_entrada == "📁 Subir archivo CSV/Excel":
        st.info("👈 Sube un archivo y selecciona una columna para comenzar.")