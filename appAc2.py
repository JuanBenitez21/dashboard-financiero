import streamlit as st
import pandas as pd
import plotly.express as px

# Configuración inicial de la página
st.set_page_config(page_title="Dashboard Financiero", layout="wide")

st.title("Actividad 2: Análisis Financiero y Económico")
st.write("Seguimiento mensual de ingresos, costos, utilidad y márgenes operativos.")

# 1. Cargar el archivo de indicadores financieros (con caché)
@st.cache_data
def cargar_financieros():
    df = pd.read_csv("financieros_actividad2.csv")
    # Convertimos el string a formato de fecha y luego a formato "Año-Mes"
    df["periodo"] = pd.to_datetime(df["periodo"]).dt.to_period("M").astype(str)
    
    # Cálculos vectorizados de las métricas principales
    df["utilidad_operativa"] = df["ingresos"] - df["costos"] - df["gastos"]
    df["margen_operativo"] = df["utilidad_operativa"] / df["ingresos"]
    return df

datos = cargar_financieros()

# 2. Seleccionar una unidad de negocio
st.sidebar.header("Filtros Financieros")
unidades_disponibles = ["Todas"] + sorted(datos["unidad_negocio"].unique())
unidad_seleccionada = st.sidebar.selectbox("Unidad de Negocio", unidades_disponibles)

# Filtrado lógico de los datos
if unidad_seleccionada != "Todas":
    datos_filtrados = datos[datos["unidad_negocio"] == unidad_seleccionada]
else:
    datos_filtrados = datos.copy()

# Cálculo dinámico de totales para el tablero superior
tot_ingresos = datos_filtrados["ingresos"].sum()
tot_costos = datos_filtrados["costos"].sum()
tot_gastos = datos_filtrados["gastos"].sum()
tot_utilidad = datos_filtrados["utilidad_operativa"].sum()

# Validación para evitar dividir por cero en el cálculo del margen global
margen_global = (tot_utilidad / tot_ingresos) if tot_ingresos > 0 else 0

# 3. Mostrar ingresos, costos, gastos, utilidad operativa y margen
col1, col2, col3, col4, col5 = st.columns(5)

with col1:
    st.metric("Ingresos", f"$ {tot_ingresos:,.0f}")
with col2:
    st.metric("Costos", f"$ {tot_costos:,.0f}")
with col3:
    st.metric("Gastos", f"$ {tot_gastos:,.0f}")
with col4:
    st.metric("Utilidad Operativa", f"$ {tot_utilidad:,.0f}")
with col5:
    st.metric("Margen Operativo", f"{margen_global:.2%}")

st.divider()

col_graf1, col_graf2 = st.columns(2)

# 4. Graficar la evolución mensual de ingresos y utilidad
with col_graf1:
    st.subheader("Evolución Mensual")
    # Agrupamos por periodo en caso de que estén seleccionadas "Todas" las unidades
    evolucion_mes = datos_filtrados.groupby("periodo", as_index=False)[["ingresos", "utilidad_operativa"]].sum()
    
    fig_linea = px.line(
        evolucion_mes,
        x="periodo",
        y=["ingresos", "utilidad_operativa"],
        markers=True,
        title="Ingresos vs Utilidad Operativa",
        labels={"value": "Monto ($)", "periodo": "Mes", "variable": "Indicador"}
    )
    # Ajustamos la leyenda para que se vea más limpia
    fig_linea.update_layout(legend_title_text='')
    st.plotly_chart(fig_linea, use_container_width=True)

# 5. Comparar unidades de negocio mediante gráficos de barras
with col_graf2:
    st.subheader("Comparativa de Unidades")
    
    # Nota: Para comparar todas las unidades de manera efectiva, 
    # usamos el DataFrame original 'datos' y no el filtrado.
    comparacion = datos.groupby("unidad_negocio", as_index=False)["utilidad_operativa"].sum()
    
    fig_barras = px.bar(
        comparacion,
        x="unidad_negocio",
        y="utilidad_operativa",
        text_auto='.2s', # Formato abreviado (ej. 1.2M)
        title="Utilidad Operativa Total por Unidad",
        labels={"utilidad_operativa": "Utilidad Operativa ($)", "unidad_negocio": "Unidad de Negocio"}
    )
    st.plotly_chart(fig_barras, use_container_width=True)

st.divider()

# 6. Incluir una lectura analítica breve
st.subheader("Lectura Analítica")
st.info("""
**Perspectiva de Rendimiento:** La gráfica de evolución temporal nos permite observar la estacionalidad de los ingresos. Un margen operativo saludable depende de que los costos y gastos no escalen en la misma proporción durante los picos de facturación. 

Al observar la comparativa por unidad de negocio, se identifica rápidamente qué segmento actúa como el principal motor de flujo de caja para la entidad, permitiendo dirigir esfuerzos estratégicos (y optimizaciones fiscales si fuera el caso) hacia las operaciones más rentables.
""")