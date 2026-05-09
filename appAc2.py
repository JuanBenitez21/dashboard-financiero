import streamlit as st
import pandas as pd
import plotly.express as px
import altair as alt

# ==========================================
# 1. Configuración y Estado del Tema
# ==========================================
st.set_page_config(page_title="Premium BI Dashboard", layout="wide", page_icon="📊")

# Inicializar el estado del tema si no existe
if 'modo_noche' not in st.session_state:
    st.session_state.modo_noche = False

# ==========================================
# 2. Inyección de CSS para Modo Noche (UX Pro)
# ==========================================
def aplicar_estilo_tema():
    if st.session_state.modo_noche:
        st.markdown("""
            <style>
            .stApp { background-color: #0e1117; color: #ffffff; }
            .stMetric { background-color: #1e2130; border-radius: 10px; padding: 15px; border: 1px solid #3d4455; }
            [data-testid="stSidebar"] { background-color: #161b22; }
            h1, h2, h3, p, span, label { color: #ffffff !important; }
            </style>
        """, unsafe_allow_html=True)
        return "plotly_dark" # Solo retornamos el de plotly
    else:
        st.markdown("""
            <style>
            .stMetric { background-color: #f0f2f6; border-radius: 10px; padding: 15px; border: 1px solid #e0e0e0; }
            </style>
        """, unsafe_allow_html=True)
        return "plotly_white"

tema_plotly = aplicar_estilo_tema()

# ==========================================
# 3. Carga y Validación (Caché Req. 3)
# ==========================================
@st.cache_data
def cargar_datos():
    try:
        df = pd.read_csv("financieros_actividad2.csv")
        df["periodo"] = pd.to_datetime(df["periodo"]).dt.to_period("M").astype(str)
        df["utilidad_operativa"] = df["ingresos"] - df["costos"] - df["gastos"]
        df["margen_operativo"] = df.apply(lambda x: x["utilidad_operativa"] / x["ingresos"] if x["ingresos"] > 0 else 0, axis=1)
        return df
    except Exception as e:
        st.error("No se pudo cargar el archivo CSV. Asegúrate de que 'financieros_actividad2.csv' esté en la carpeta.")
        st.stop()

datos = cargar_datos()

# ==========================================
# 4. Barra Lateral Mejorada (Req. 4)
# ==========================================
with st.sidebar:
    st.title("⚙️ Configuración")
    
    # Interruptor Modo Noche / Día
    st.session_state.modo_noche = st.toggle("Modo Noche 🌙", value=st.session_state.modo_noche)
    
    st.divider()
    st.header("🔍 Filtros de Análisis")
    
    # Lógica de "Seleccionar Todas"
    unidades_disponibles = sorted(datos["unidad_negocio"].unique())
    seleccionar_todas = st.checkbox("Seleccionar todas las unidades", value=True)
    
    if seleccionar_todas:
        unidad_seleccionada = st.multiselect(
            "Unidad de Negocio:",
            options=unidades_disponibles,
            default=unidades_disponibles
        )
    else:
        unidad_seleccionada = st.multiselect(
            "Unidad de Negocio:",
            options=unidades_disponibles
        )

    # Filtro de Periodos
    periodos_disponibles = sorted(datos["periodo"].unique())
    periodo_inicio, periodo_fin = st.select_slider(
        "Rango Temporal:",
        options=periodos_disponibles,
        value=(periodos_disponibles[0], periodos_disponibles[-1])
    )

# Filtrado de datos
datos_filtrados = datos[
    (datos["unidad_negocio"].isin(unidad_seleccionada)) &
    (datos["periodo"] >= periodo_inicio) &
    (datos["periodo"] <= periodo_fin)
]

# ==========================================
# 5. Dashboard Principal
# ==========================================
st.title("📈 Dashboard Estratégico de BI")
st.caption(f"Visualización en modo {'Noche' if st.session_state.modo_noche else 'Día'}")

if datos_filtrados.empty:
    st.warning("⚠️ No hay datos para la selección actual.")
    st.stop()

# KPIs
tot_ingresos = datos_filtrados["ingresos"].sum()
tot_utilidad = datos_filtrados["utilidad_operativa"].sum()
margen_global = (tot_utilidad / tot_ingresos) if tot_ingresos > 0 else 0

kpi1, kpi2, kpi3 = st.columns(3)
kpi1.metric("Ingresos Totales", f"$ {tot_ingresos:,.0f}")
kpi2.metric("Utilidad Operativa", f"$ {tot_utilidad:,.0f}")
kpi3.metric("Margen Global", f"{margen_global:.2%}")

st.divider()

# Pestañas
tab_graficos, tab_tabla = st.tabs(["📊 Análisis Visual", "📋 Detalle de Datos"])

with tab_graficos:
    col_a, col_b = st.columns(2)
    
    with col_a:
        evolucion = datos_filtrados.groupby("periodo", as_index=False)["ingresos"].sum()
        fig = px.line(evolucion, x="periodo", y="ingresos", title="Tendencia de Ingresos", 
                      template=tema_plotly, markers=True)
        # Cambio aquí: width="stretch" en lugar de use_container_width=True
        st.plotly_chart(fig, width="stretch")
        
    with col_b:
        comp = datos_filtrados.groupby("unidad_negocio", as_index=False)["utilidad_operativa"].sum()
        
        # Corrección de colores dinámicos para Altair sin romper la API de Streamlit
        color_texto = "white" if st.session_state.modo_noche else "black"
        
        chart = alt.Chart(comp).mark_bar().encode(
            x=alt.X("utilidad_operativa:Q", title="Utilidad ($)"),
            y=alt.Y("unidad_negocio:N", sort='-x', title="Unidad"),
            color=alt.value("#00d4ff") if st.session_state.modo_noche else alt.value("#007bff"),
            tooltip=["unidad_negocio", "utilidad_operativa"]
        ).properties(
            title="Utilidad por Unidad", height=300
        ).configure_axis(
            labelColor=color_texto, titleColor=color_texto
        ).configure_title(
            color=color_texto
        )
        
        # Cambio aquí: se eliminó el argumento `theme` y se reemplazó el width
        st.altair_chart(chart, width="stretch")

with tab_tabla:
    st.subheader("Registros Filtrados")
    # Cambio aquí: width="stretch" en lugar de use_container_width=True
    st.dataframe(datos_filtrados, width="stretch")

# Lectura Analítica
st.info(f"""
**Análisis del Consultor:**
La unidad de negocio con mayor impacto actual es visible en la comparativa de barras. 
El margen del **{margen_global:.2%}** indica una salud financiera {'óptima' if margen_global > 0.15 else 'que requiere revisión'}.
""")