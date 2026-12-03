import streamlit as st
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# Configuración de página
st.set_page_config(
    page_title="Visualizador de Lógica Difusa",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Estilo personalizado moderno
st.markdown("""
<style>
    .main-title {
        font-size: 2.2rem;
        font-weight: 700;
        color: #F8FAFC;
        margin-bottom: 0.2rem;
    }
    .sub-title {
        font-size: 1rem;
        color: #94A3B8;
        margin-bottom: 1.5rem;
    }
    .metric-card {
        background-color: #1E293B;
        border: 1px solid #334155;
        border-radius: 10px;
        padding: 15px;
        margin-bottom: 10px;
    }
</style>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────────────────────────────────────
#  FUNCIONES MATEMÁTICAS DE PERTENENCIA
# ─────────────────────────────────────────────────────────────────────────────
def trap_mf(x: np.ndarray, a: float, b: float, c: float, d: float) -> np.ndarray:
    """Función de pertenencia trapezoidal con manejo seguro de divisiones por cero."""
    y = np.zeros_like(x, dtype=float)
    # Tramo de subida (a -> b)
    if b > a:
        mask_rise = (x >= a) & (x < b)
        y[mask_rise] = (x[mask_rise] - a) / (b - a)
    elif b == a:
        y[x == a] = 1.0

    # Meseta (b -> c)
    mask_top = (x >= b) & (x <= c)
    y[mask_top] = 1.0

    # Tramo de bajada (c -> d)
    if d > c:
        mask_fall = (x > c) & (x <= d)
        y[mask_fall] = (d - x[mask_fall]) / (d - c)
    elif d == c:
        y[x == c] = 1.0

    return np.clip(y, 0.0, 1.0)


def gauss_mf(x: np.ndarray, mu: float, sigma: float) -> np.ndarray:
    """Función de pertenencia gaussiana centrada en mu con desviación sigma."""
    sigma = max(sigma, 1e-4)
    return np.exp(-0.5 * ((x - mu) / sigma) ** 2)


# ─────────────────────────────────────────────────────────────────────────────
#  BARRA LATERAL - CONTROLES
# ─────────────────────────────────────────────────────────────────────────────
st.sidebar.markdown("## ⚙️ Configuración del Universo")
x_min = st.sidebar.number_input("X Mínimo", value=0.0, step=1.0)
x_max = st.sidebar.number_input("X Máximo", value=10.0, step=1.0)

if x_min >= x_max:
    st.sidebar.error("Error: X Mínimo debe ser estrictamente menor que X Máximo.")
    st.stop()

# Crear vector de universo de discurso
x = np.linspace(x_min, x_max, 500)

st.sidebar.markdown("---")
st.sidebar.markdown("### 🔷 Función Trapezoidal")
st.sidebar.caption("Parámetros: $a < b \\le c < d$")

# Sliders interactivos con auto-ajuste y validación
a = st.sidebar.slider("Inicio subida (a)", float(x_min), float(x_max), float(np.clip(2.0, x_min, x_max)), step=0.1)

# Asegurar b >= a
b_min = float(a)
b_default = float(max(4.0, b_min))
b = st.sidebar.slider("Inicio meseta (b)", float(x_min), float(x_max), float(np.clip(b_default, b_min, x_max)), step=0.1)
if b < a:
    b = a

# Asegurar c >= b
c_min = float(b)
c_default = float(max(6.0, c_min))
c = st.sidebar.slider("Fin meseta (c)", float(x_min), float(x_max), float(np.clip(c_default, c_min, x_max)), step=0.1)
if c < b:
    c = b

# Asegurar d >= c
d_min = float(c)
d_default = float(max(8.0, d_min))
d = st.sidebar.slider("Fin caída (d)", float(x_min), float(x_max), float(np.clip(d_default, d_min, x_max)), step=0.1)
if d < c:
    d = c

st.sidebar.markdown("---")
st.sidebar.markdown("### 🔴 Función Gaussiana")
st.sidebar.caption("Parámetros: $\\mu$ (centro), $\\sigma$ (ancho)")

mu = st.sidebar.slider("Centro (μ)", float(x_min), float(x_max), float(np.clip(5.0, x_min, x_max)), step=0.1)
sigma = st.sidebar.slider("Desviación estándar (σ)", 0.1, 5.0, 1.2, step=0.05)

st.sidebar.markdown("---")
view_mode = st.sidebar.radio("Modo de Vista", ["Superpuesto (Gráfico Único)", "Subplots Separados"], index=0)

# ─────────────────────────────────────────────────────────────────────────────
#  CÁLCULO DE PERTENENCIA
# ─────────────────────────────────────────────────────────────────────────────
y_trap = trap_mf(x, a, b, c, d)
y_gauss = gauss_mf(x, mu, sigma)

# ─────────────────────────────────────────────────────────────────────────────
#  ÁREA PRINCIPAL DE VISUALIZACIÓN
# ─────────────────────────────────────────────────────────────────────────────
st.markdown('<div class="main-title">📈 Visualizador de Funciones de Pertenencia Difusa</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-title">Explorador interactivo en tiempo real para funciones de pertenencia Trapezoidales y Gaussianas.</div>', unsafe_allow_html=True)

# Tarjetas con valores actuales
col1, col2, col3 = st.columns(3)
with col1:
    st.info(f"**🔷 Trapezoidal:** $a={a:.1f},\\ b={b:.1f},\\ c={c:.1f},\\ d={d:.1f}$")
with col2:
    st.warning(f"**🔴 Gaussiana:** $\\mu={mu:.1f},\\ \\sigma={sigma:.2f}$")
with col3:
    st.success(f"**🌐 Universo X:** $[{x_min:.1f}, {x_max:.1f}]$")

# ─────────────────────────────────────────────────────────────────────────────
#  GRÁFICO INTERACTIVO PLOTLY
# ─────────────────────────────────────────────────────────────────────────────
if view_mode == "Superpuesto (Gráfico Único)":
    fig = go.Figure()

    # Área y línea Trapezoidal
    fig.add_trace(go.Scatter(
        x=x, y=y_trap,
        mode='lines',
        name=f'Trapezoidal [a={a:.1f}, b={b:.1f}, c={c:.1f}, d={d:.1f}]',
        line=dict(color='#38BDF8', width=3.5),
        fill='tozeroy',
        fillcolor='rgba(56, 189, 248, 0.20)',
        hovertemplate='<b>Trapezoidal</b><br>x: %{x:.2f}<br>μ(x): %{y:.3f}<extra></extra>'
    ))

    # Área y línea Gaussiana
    fig.add_trace(go.Scatter(
        x=x, y=y_gauss,
        mode='lines',
        name=f'Gaussiana [μ={mu:.1f}, σ={sigma:.2f}]',
        line=dict(color='#F43F5E', width=3.5, dash='solid'),
        fill='tozeroy',
        fillcolor='rgba(244, 63, 94, 0.20)',
        hovertemplate='<b>Gaussiana</b><br>x: %{x:.2f}<br>μ(x): %{y:.3f}<extra></extra>'
    ))

    fig.update_layout(
        title={
            'text': "<b>Comparación de Funciones de Pertenencia Interactiva</b>",
            'x': 0.5,
            'xanchor': 'center',
            'font': {'size': 20, 'color': '#F8FAFC'}
        },
        xaxis=dict(
            title="<b>Universo de Discurso (X)</b>",
            range=[x_min, x_max],
            gridcolor='#334155',
            zerolinecolor='#475569',
            tickfont=dict(color='#E2E8F0'),
            titlefont=dict(color='#E2E8F0', size=14)
        ),
        yaxis=dict(
            title="<b>Grado de Pertenencia μ(x)</b>",
            range=[0, 1.1],
            gridcolor='#334155',
            zerolinecolor='#475569',
            tickfont=dict(color='#E2E8F0'),
            titlefont=dict(color='#E2E8F0', size=14)
        ),
        plot_bgcolor='#0F172A',
        paper_bgcolor='#0F172A',
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1,
            font=dict(color='#F1F5F9', size=12),
            bgcolor='rgba(30, 41, 59, 0.8)',
            bordercolor='#475569',
            borderwidth=1
        ),
        hovermode="x unified",
        margin=dict(l=50, r=40, t=80, b=50),
        height=550
    )

else:
    fig = make_subplots(
        rows=1, cols=2,
        subplot_titles=(
            f"<b>Función Trapezoidal</b> (a={a:.1f}, b={b:.1f}, c={c:.1f}, d={d:.1f})",
            f"<b>Función Gaussiana</b> (μ={mu:.1f}, σ={sigma:.2f})"
        )
    )

    # Subplot 1: Trapezoidal
    fig.add_trace(
        go.Scatter(
            x=x, y=y_trap,
            mode='lines',
            name='Trapezoidal',
            line=dict(color='#38BDF8', width=3),
            fill='tozeroy',
            fillcolor='rgba(56, 189, 248, 0.25)',
            hovertemplate='x: %{x:.2f}<br>μ(x): %{y:.3f}<extra></extra>'
        ),
        row=1, col=1
    )

    # Subplot 2: Gaussiana
    fig.add_trace(
        go.Scatter(
            x=x, y=y_gauss,
            mode='lines',
            name='Gaussiana',
            line=dict(color='#F43F5E', width=3),
            fill='tozeroy',
            fillcolor='rgba(244, 63, 94, 0.25)',
            hovertemplate='x: %{x:.2f}<br>μ(x): %{y:.3f}<extra></extra>'
        ),
        row=1, col=2
    )

    fig.update_layout(
        title={
            'text': "<b>Comparación de Funciones de Pertenencia Interactiva</b>",
            'x': 0.5,
            'xanchor': 'center',
            'font': {'size': 20, 'color': '#F8FAFC'}
        },
        plot_bgcolor='#0F172A',
        paper_bgcolor='#0F172A',
        font=dict(color='#F8FAFC'),
        showlegend=False,
        height=500,
        margin=dict(l=50, r=40, t=80, b=50)
    )

    for i in [1, 2]:
        fig.update_xaxes(
            title_text="<b>Universo de Discurso (X)</b>",
            range=[x_min, x_max],
            gridcolor='#334155',
            zerolinecolor='#475569',
            row=1, col=i
        )
        fig.update_yaxes(
            title_text="<b>Grado de Pertenencia μ(x)</b>",
            range=[0, 1.1],
            gridcolor='#334155',
            zerolinecolor='#475569',
            row=1, col=i
        )

st.plotly_chart(fig, use_container_width=True)

# ─────────────────────────────────────────────────────────────────────────────
#  TABLA DE VALORES EVALUADOS
# ─────────────────────────────────────────────────────────────────────────────
with st.expander("📊 Ver tabla de valores en puntos de prueba"):
    eval_points = np.linspace(x_min, x_max, 11)
    trap_vals = trap_mf(eval_points, a, b, c, d)
    gauss_vals = gauss_mf(eval_points, mu, sigma)

    data = {
        "Punto X": [f"{pt:.2f}" for pt in eval_points],
        "μ Trapezoidal": [f"{v:.4f}" for v in trap_vals],
        "μ Gaussiana": [f"{v:.4f}" for v in gauss_vals]
    }
    st.table(data)
