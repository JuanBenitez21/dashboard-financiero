import streamlit as st
import pandas as pd
import plotly.express as px
import altair as alt

# ==========================================
# 1. Configuración de Página
# ==========================================
st.set_page_config(page_title="Fintech BI Pro", layout="wide", page_icon="✨", initial_sidebar_state="expanded")

# CSS seguro (sin espacios a la izquierda para evitar que se muestre como texto)
st.markdown("""
<style>
#MainMenu {visibility: hidden;}
footer {visibility: hidden;}
header {visibility: hidden;}
[data-testid="stMetric"] {
border-left: 5px solid #007BFF;
background-color: #ffffff;
padding: 15px;
border-radius: 10px;
box-shadow: 0 2px 4px rgba(0,0,0,0.1);
}
</style>
""", unsafe_allow_html=True)

# ==========================================
# 2. Carga y Validación
# ==========================================
@st.cache_data
def cargar_datos():
    try:
        df = pd.read_csv("financieros_actividad2.csv")
        df["periodo"] = pd.to_datetime(df["periodo"]).dt.to_period("M").astype(str)
        df["utilidad_operativa"] = df["ingresos"] - df["costos"] - df["gastos"]
        df["margen_operativo"] = df.apply(lambda x: x["utilidad_operativa"] / x["ingresos"] if x["ingresos"] > 0 else 0, axis=1)
        return df
    except Exception:
        st.error("🚨 No se encontró el archivo 'financieros_actividad2.csv'.")
        st.stop()

datos = cargar_datos()

# ==========================================
# 3. Barra Lateral (Filtros en Acordeón)
# ==========================================
with st.sidebar:
    st.markdown("### ⚙️ Centro de Control")
    st.write("") # Espaciador
    
    with st.expander("🔍 Parámetros de Análisis", expanded=True):
        unidades_disponibles = sorted(datos["unidad_negocio"].unique())
        seleccionar_todas = st.checkbox("Seleccionar todas las unidades", value=True)
        
        unidad_seleccionada = st.multiselect(
            "Unidad de Negocio:",
            options=unidades_disponibles,
            default=unidades_disponibles if seleccionar_todas else [],
            help="Selecciona una o varias áreas para comparar su rendimiento."
        )

        periodos_disponibles = sorted(datos["periodo"].unique())
        periodo_inicio, periodo_fin = st.select_slider(
            "Rango Temporal:",
            options=periodos_disponibles,
            value=(periodos_disponibles[0], periodos_disponibles[-1]),
            help="Desliza para acotar el análisis histórico."
        )

# Filtrado
datos_filtrados = datos[
    (datos["unidad_negocio"].isin(unidad_seleccionada)) &
    (datos["periodo"] >= periodo_inicio) &
    (datos["periodo"] <= periodo_fin)
]

# ==========================================
# 4. Interfaz Principal
# ==========================================
st.title("✨ Financial Intelligence Core")
st.markdown("<p style='font-size: 1.1rem; opacity: 0.8;'>Monitoreo estratégico de ingresos, costos operativos y flujos de caja.</p>", unsafe_allow_html=True)

if datos_filtrados.empty:
    st.warning("🔭 El radar no detecta datos. Por favor, amplía los filtros en el menú lateral.")
    st.stop()

st.write("")

# KPIs Dinámicos
tot_ingresos = datos_filtrados["ingresos"].sum()
tot_utilidad = datos_filtrados["utilidad_operativa"].sum()
margen_global = (tot_utilidad / tot_ingresos) if tot_ingresos > 0 else 0

kpi1, kpi2, kpi3 = st.columns(3)
kpi1.metric("💵 Ingresos Brutos", f"$ {tot_ingresos:,.0f}", help="Ingresos totales antes de deducciones")
kpi2.metric("🎯 Utilidad Operativa", f"$ {tot_utilidad:,.0f}", help="Ingresos menos costos y gastos")
kpi3.metric("📈 Margen Operativo Global", f"{margen_global:.2%}", delta="Saludable" if margen_global > 0.15 else "Riesgo", delta_color="normal" if margen_global > 0.15 else "inverse")

st.write("")
st.write("")

# ==========================================
# 5. Pestañas Analíticas
# ==========================================
tab_graficos, tab_tabla = st.tabs(["📊 Radar Analítico", "📋 Datamart Detallado"])

with tab_graficos:
    with st.container():
        col_graf_1, col_graf_2 = st.columns(2, gap="large")
        
        with col_graf_1:
            st.markdown("#### 📉 Crecimiento vs. Rentabilidad")
            evolucion = datos_filtrados.groupby("periodo", as_index=False)[["ingresos", "utilidad_operativa"]].sum()
            
            fig_linea = px.area(evolucion, x="periodo", y=["ingresos", "utilidad_operativa"], 
                                color_discrete_sequence=["#3b82f6", "#10b981"])
            
            fig_linea.update_layout(
                legend_title_text='', 
                xaxis_title="", 
                yaxis_title="Monto (COP)",
                margin=dict(l=0, r=0, t=10, b=0)
            )
            st.plotly_chart(fig_linea, width="stretch")
            
        with col_graf_2:
            st.markdown("#### 🏆 Top Generadores de Caja")
            comp = datos_filtrados.groupby("unidad_negocio", as_index=False)["utilidad_operativa"].sum()
            
            chart = alt.Chart(comp).mark_bar(cornerRadiusEnd=6, color="#3b82f6").encode(
                x=alt.X("utilidad_operativa:Q", title="", axis=alt.Axis(grid=False, format='s')),
                y=alt.Y("unidad_negocio:N", sort='-x', title="", axis=alt.Axis(grid=False)),
                tooltip=[alt.Tooltip("unidad_negocio", title="Unidad"), alt.Tooltip("utilidad_operativa", title="Utilidad", format=",.0f")]
            ).properties(
                height=350
            )
            st.altair_chart(chart, width="stretch")

with tab_tabla:
    st.markdown("#### Auditoría de Registros")
    st.dataframe(
        datos_filtrados,
        column_config={
            "periodo": st.column_config.TextColumn("Periodo (Mes)"),
            "unidad_negocio": st.column_config.TextColumn("Unidad"),
            "ingresos": st.column_config.NumberColumn("Ingresos Brutos", format="$ %d"),
            "costos": st.column_config.NumberColumn("Costos Directos", format="$ %d"),
            "gastos": st.column_config.NumberColumn("Gastos Admin.", format="$ %d"),
            "utilidad_operativa": st.column_config.NumberColumn("Utilidad Operativa", format="$ %d"),
            "margen_operativo": st.column_config.ProgressColumn("Margen %", format="%.2f", min_value=0, max_value=1)
        },
        hide_index=True,
        width="stretch"
    )

st.divider()
st.caption("🚀 Análisis Financiero y Económico. Datos procesados en tiempo real.")