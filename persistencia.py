#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
=============================================================================
  PERSISTENCIA DIFUSA — INTERACTIVO
=============================================================================
  Panel interactivo con sliders para configurar en tiempo real las
  funciones de membresia Trapezoidal y Gaussiana.

  Mueve los sliders para definir las zonas:
     FRIO   (baja persistencia)  — color azul
     MEDIO  (persistencia media) — color amarillo
     CALOR  (alta persistencia)  — color rojo

  Dependencias:
    pip install matplotlib numpy

  Uso:
    python persistencia.py
=============================================================================
"""

import sys
import io
import numpy as np
import matplotlib
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider, Button, RadioButtons
from matplotlib.patches import FancyBboxPatch

# Fix Windows encoding
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

# ─────────────────────────────────────────────────────────────────────────────
#  DOMINIO
# ─────────────────────────────────────────────────────────────────────────────
X_MIN, X_MAX, X_PTS = 0, 20, 300
x = np.linspace(X_MIN, X_MAX, X_PTS)

# ─────────────────────────────────────────────────────────────────────────────
#  FUNCIONES DE MEMBRESIA
# ─────────────────────────────────────────────────────────────────────────────

def trimf(x, a, b, c, d):
    """Trapezoidal: [a, b, c, d] -> subida a->b, mesa b->c, bajada c->d."""
    y = np.zeros_like(x, dtype=float)
    s = (b > a)
    y[s & (x >= a) & (x < b)] = (x[s & (x >= a) & (x < b)] - a) / (b - a) if b != a else 1.0
    y[(x >= b) & (x <= c)] = 1.0
    d2 = (d > c)
    y[d2 & (x > c) & (x <= d)] = (d - x[d2 & (x > c) & (x <= d)]) / (d - c) if d != c else 1.0
    return y


def gaussmf(x, center, sigma):
    """Gaussiana: campana centrada en 'center' con ancho 'sigma'."""
    sigma = max(sigma, 0.01)
    return np.exp(-((x - center) ** 2) / (2 * sigma ** 2))


# ─────────────────────────────────────────────────────────────────────────────
#  INTERFAZ INTERACTIVA
# ─────────────────────────────────────────────────────────────────────────────

def crear_interfaz():
    fig = plt.figure(figsize=(16, 10))
    fig.patch.set_facecolor('#0F172A')
    fig.canvas.manager.set_window_title('PERSISTENCIA DIFUSA — Panel Interactivo')

    # ── Layout principal ──
    ax_main = fig.add_axes([0.05, 0.28, 0.55, 0.65])   # Grafico principal
    ax_info = fig.add_axes([0.63, 0.28, 0.35, 0.65])    # Panel de info
    ax_tipo = fig.add_axes([0.05, 0.02, 0.18, 0.22])    # Radio buttons tipo
    ax_reset = fig.add_axes([0.25, 0.02, 0.12, 0.07])   # Boton reset

    ax_main.set_facecolor('#1E293B')
    ax_info.set_facecolor('#1E293B')
    ax_info.set_xticks([])
    ax_info.set_yticks([])

    # ── Colores de zonas ──
    C_FRIO  = '#3B82F6'   # Azul
    C_MEDIO = '#EAB308'   # Amarillo
    C_CALOR = '#EF4444'   # Rojo

    # ── Estado inicial de sliders ──
    # Trapezoidal: [a, b, c, d] para cada zona
    init_trap = {
        'frio_a': 0,  'frio_b': 0,  'frio_c': 2,  'frio_d': 5,
        'medio_a': 3, 'medio_b': 7, 'medio_c': 11, 'medio_d': 15,
        'calor_a': 12, 'calor_b': 16, 'calor_c': 20, 'calor_d': 20,
    }
    # Gaussiana: (center, sigma) para cada zona
    init_gauss = {
        'frio_c': 2.5,  'frio_s': 1.8,
        'medio_c': 9.0, 'medio_s': 2.5,
        'calor_c': 17.0, 'calor_s': 2.0,
    }

    # ── Radio buttons: Tipo de funcion ──
    radio = RadioButtons(ax_tipo, ['Trapezoidal', 'Gaussiana'])
    for lbl in radio.labels:
        lbl.set_color('white')
        lbl.set_fontsize(11)

    # ── Boton Reset ──
    btn_reset = Button(ax_reset, 'Reset Valores', color='#475569', hovercolor='#64748B')
    btn_reset.label.set_color('white')
    btn_reset.label.set_fontsize(10)

    # ── Crear sliders ──
    sliders = {}
    slider_axes = []

    def crear_slider(nombre, valmin, valmax, valinit, color, label):
        ax_s = fig.add_axes([0.05, 0.0, 1.0, 0.03])  # Se reposiciona despues
        s = Slider(ax_s, label, valmin, valmax,
                   valinit=valinit, valstep=0.1,
                   color=color, initcolor='none')
        s.label.set_color('white')
        s.label.set_fontsize(8)
        s.valtext.set_color('white')
        s.valtext.set_fontsize(8)
        s.track.set_facecolor('#334155')
        s.track.set_height(0.03)
        s.poly.set_facecolor(color)
        sliders[nombre] = s
        slider_axes.append(ax_s)
        return s

    # Sliders Trapezoidal (12 sliders)
    trap_sliders = []
    trap_labels = ['Frio a', 'Frio b', 'Frio c', 'Frio d',
                   'Medio a', 'Medio b', 'Medio c', 'Medio d',
                   'Calor a', 'Calor b', 'Calor c', 'Calor d']
    trap_keys = ['frio_a', 'frio_b', 'frio_c', 'frio_d',
                 'medio_a', 'medio_b', 'medio_c', 'medio_d',
                 'calor_a', 'calor_b', 'calor_c', 'calor_d']
    trap_colors = [C_FRIO]*4 + [C_MEDIO]*4 + [C_CALOR]*4

    for i, (key, label, color) in enumerate(zip(trap_keys, trap_labels, trap_colors)):
        s = crear_slider(key, 0, 20, init_trap[key], color, label)
        trap_sliders.append(s)

    # Sliders Gaussian (6 sliders)
    gauss_sliders = []
    gauss_labels = ['Frio Centro', 'Frio Sigma',
                    'Medio Centro', 'Medio Sigma',
                    'Calor Centro', 'Calor Sigma']
    gauss_keys = ['frio_c', 'frio_s', 'medio_c', 'medio_s', 'calor_c', 'calor_s']
    gauss_colors = [C_FRIO]*2 + [C_MEDIO]*2 + [C_CALOR]*2

    for key, label, color in zip(gauss_keys, gauss_labels, gauss_colors):
        valmax = 20 if 'c' in key else 10
        s = crear_slider(key, 0.1, valmax, init_gauss[key], color, label)
        gauss_sliders.append(s)

    # ── Posicionar sliders en columnas ──
    def reposicionar_sliders():
        """Reposiciona los sliders visibles en una cuadricula organizada."""
        visibles = []
        for s in sliders.values():
            if s.ax.get_visible():
                visibles.append(s)

        n = len(visibles)
        if n == 0:
            return

        cols = 3
        rows = (n + cols - 1) // cols
        left_start = 0.05
        width = 0.27
        gap_x = 0.01
        bottom_start = 0.02
        height = 0.018
        gap_y = 0.025

        for i, s in enumerate(visibles):
            col = i % cols
            row = i // cols
            left = left_start + col * (width + gap_x)
            bottom = bottom_start + row * (height + gap_y)
            s.ax.set_position([left, bottom, width, height])
            s.ax.set_visible(True)

    def ocultar_sliders():
        for s in sliders.values():
            s.ax.set_visible(False)

    # ── Funcion de actualizacion ──
    def actualizar(val=None):
        tipo = radio.value_selected
        ax_main.clear()
        ax_main.set_facecolor('#1E293B')

        if tipo == 'Trapezoidal':
            a1 = sliders['frio_a'].val
            b1 = sliders['frio_b'].val
            c1 = sliders['frio_c'].val
            d1 = sliders['frio_d'].val
            a2 = sliders['medio_a'].val
            b2 = sliders['medio_b'].val
            c2 = sliders['medio_c'].val
            d2 = sliders['medio_d'].val
            a3 = sliders['calor_a'].val
            b3 = sliders['calor_b'].val
            c3 = sliders['calor_c'].val
            d3 = sliders['calor_d'].val

            # Asegurar orden: a <= b <= c <= d
            a1, b1, c1, d1 = sorted([a1, b1, c1, d1])
            a2, b2, c2, d2 = sorted([a2, b2, c2, d2])
            a3, b3, c3, d3 = sorted([a3, b3, c3, d3])

            mf_frio  = trimf(x, a1, b1, c1, d1)
            mf_medio = trimf(x, a2, b2, c2, d2)
            mf_calor = trimf(x, a3, b3, c3, d3)

            params_text = (
                f"TRAPESOIDE:\n\n"
                f"FRIO [a,b,c,d]:\n"
                f"  [{a1:.1f}, {b1:.1f}, {c1:.1f}, {d1:.1f}]\n\n"
                f"MEDIO [a,b,c,d]:\n"
                f"  [{a2:.1f}, {b2:.1f}, {c2:.1f}, {d2:.1f}]\n\n"
                f"CALOR [a,b,c,d]:\n"
                f"  [{a3:.1f}, {b3:.1f}, {c3:.1f}, {d3:.1f}]"
            )
        else:
            c1 = sliders['frio_c'].val
            s1 = sliders['frio_s'].val
            c2 = sliders['medio_c'].val
            s2 = sliders['medio_s'].val
            c3 = sliders['calor_c'].val
            s3 = sliders['calor_s'].val

            mf_frio  = gaussmf(x, c1, s1)
            mf_medio = gaussmf(x, c2, s2)
            mf_calor = gaussmf(x, c3, s3)

            params_text = (
                f"GAUSSIANA:\n\n"
                f"FRIO (centro, sigma):\n"
                f"  ({c1:.1f}, {s1:.1f})\n\n"
                f"MEDIO (centro, sigma):\n"
                f"  ({c2:.1f}, {s2:.1f})\n\n"
                f"CALOR (centro, sigma):\n"
                f"  ({c3:.1f}, {s3:.1f})"
            )

        # ── Zonas de color de fondo ──
        # Determinar limites de cada zona donde la membresia > 0.1
        umbral = 0.1
        zonas = [
            (mf_frio,  C_FRIO,  'FRIO'),
            (mf_medio, C_MEDIO, 'MEDIO'),
            (mf_calor, C_CALOR, 'CALOR'),
        ]

        for mf, color, nombre in zonas:
            mask = mf > umbral
            if np.any(mask):
                idx = np.where(mask)[0]
                x_start = x[idx[0]]
                x_end = x[idx[-1]]
                ax_main.axvspan(x_start, x_end, alpha=0.08, color=color)

        # ── Plotear funciones ──
        ax_main.fill_between(x, mf_frio,  alpha=0.3, color=C_FRIO)
        ax_main.fill_between(x, mf_medio, alpha=0.3, color=C_MEDIO)
        ax_main.fill_between(x, mf_calor, alpha=0.3, color=C_CALOR)

        ax_main.plot(x, mf_frio,  color=C_FRIO,  linewidth=2.5, label='FRIO (Baja persistencia)')
        ax_main.plot(x, mf_medio, color=C_MEDIO, linewidth=2.5, label='MEDIO (Media persistencia)')
        ax_main.plot(x, mf_calor, color=C_CALOR, linewidth=2.5, label='CALOR (Alta persistencia)')

        # ── Etiquetas de zona en el grafico ──
        for mf, color, nombre in zonas:
            mask = mf > umbral
            if np.any(mask):
                idx = np.where(mask)[0]
                centro_x = x[idx[len(idx)//2]]
                ax_main.text(centro_x, 1.05, nombre, ha='center', va='bottom',
                            fontsize=12, fontweight='bold', color=color, alpha=0.9)

        # ── Linea punteada de interseccion ──
        # Frio-Medio
        diff_fm = mf_frio - mf_medio
        sign_change_fm = np.where(np.diff(np.sign(diff_fm)))[0]
        for idx_i in sign_change_fm:
            ax_main.plot(x[idx_i], mf_frio[idx_i], 'o', color='white',
                        markersize=8, markeredgecolor='#94A3B8', markeredgewidth=2, zorder=10)
            ax_main.axvline(x=x[idx_i], color='#94A3B8', linestyle=':', alpha=0.4)

        # Medio-Calor
        diff_mc = mf_medio - mf_calor
        sign_change_mc = np.where(np.diff(np.sign(diff_mc)))[0]
        for idx_i in sign_change_mc:
            ax_main.plot(x[idx_i], mf_medio[idx_i], 'o', color='white',
                        markersize=8, markeredgecolor='#94A3B8', markeredgewidth=2, zorder=10)
            ax_main.axvline(x=x[idx_i], color='#94A3B8', linestyle=':', alpha=0.4)

        # ── Estilo del grafico principal ──
        ax_main.set_title(f'PERSISTENCIA DIFUSA — {tipo}',
                         fontsize=14, fontweight='bold', color='white', pad=15)
        ax_main.set_xlabel('Intentos / Tiempo', fontsize=11, color='#94A3B8')
        ax_main.set_ylabel('Grado de Membresia', fontsize=11, color='#94A3B8')
        ax_main.set_ylim(-0.05, 1.2)
        ax_main.set_xlim(X_MIN, X_MAX)
        ax_main.tick_params(colors='#94A3B8')
        for spine in ax_main.spines.values():
            spine.set_color('#475569')
        ax_main.grid(True, alpha=0.15, color='#475569')

        # ── Leyenda ──
        leg = ax_main.legend(loc='upper center', fontsize=9, framealpha=0.8,
                            ncol=3, bbox_to_anchor=(0.5, -0.08))
        leg.get_frame().set_facecolor('#1E293B')
        leg.get_frame().set_edgecolor('#475569')
        for txt in leg.get_texts():
            txt.set_color('white')

        # ── Panel de informacion ──
        ax_info.clear()
        ax_info.set_facecolor('#1E293B')
        ax_info.set_xticks([])
        ax_info.set_yticks([])
        for spine in ax_info.spines.values():
            spine.set_color('#475569')

        # Titulo del panel
        ax_info.text(0.5, 0.97, 'VALORES ACTUALES', ha='center', va='top',
                    fontsize=12, fontweight='bold', color='white',
                    transform=ax_info.transAxes)
        ax_info.axhline(y=0.93, xmin=0.1, xmax=0.9, color='#475569')

        # Parametros
        ax_info.text(0.05, 0.88, params_text, ha='left', va='top',
                    fontsize=9, color='#CBD5E1', family='monospace',
                    transform=ax_info.transAxes, linespacing=1.4)

        # ── Valores en puntos clave ──
        puntos_clave = [1, 5, 10, 15, 20]
        ax_info.axhline(y=0.38, xmin=0.1, xmax=0.9, color='#475569')
        ax_info.text(0.5, 0.36, 'VALORES EN PUNTOS CLAVE', ha='center', va='top',
                    fontsize=10, fontweight='bold', color='white',
                    transform=ax_info.transAxes)

        tabla_text = f"{'Intento':>8} | {'Frio':>6} | {'Medio':>6} | {'Calor':>6}\n"
        tabla_text += "-" * 42 + "\n"
        for p in puntos_clave:
            idx_p = min(int(p / X_MAX * (X_PTS - 1)), X_PTS - 1)
            tabla_text += f"{p:>8} | {mf_frio[idx_p]:>6.3f} | {mf_medio[idx_p]:>6.3f} | {mf_calor[idx_p]:>6.3f}\n"

        ax_info.text(0.05, 0.33, tabla_text, ha='left', va='top',
                    fontsize=8, color='#CBD5E1', family='monospace',
                    transform=ax_info.transAxes, linespacing=1.6,
                    bbox=dict(boxstyle='round,pad=0.5', facecolor='#0F172A',
                             edgecolor='#475569', alpha=0.8))

        # ── Leyenda de colores ──
        ax_info.text(0.5, 0.04, 'FRIO = Baja persistencia\nMEDIO = Crecimiento\nCALOR = Exito sostenido',
                    ha='center', va='bottom', fontsize=9, color='#94A3B8',
                    transform=ax_info.transAxes, style='italic')

        fig.canvas.draw_idle()

    # ── Conectar sliders ──
    for s in sliders.values():
        s.on_changed(actualizar)

    # ── Radio buttons: cambiar tipo ──
    def cambiar_tipo(label):
        ocultar_sliders()
        if label == 'Trapezoidal':
            for s in trap_sliders:
                s.ax.set_visible(True)
        else:
            for s in gauss_sliders:
                s.ax.set_visible(True)
        reposicionar_sliders()
        actualizar()

    radio.on_clicked(cambiar_tipo)

    # ── Boton Reset ──
    def reset_valores(event):
        if radio.value_selected == 'Trapezoidal':
            for s, key in zip(trap_sliders, trap_keys):
                s.reset()
        else:
            for s, key in zip(gauss_sliders, gauss_keys):
                s.reset()

    btn_reset.on_clicked(reset_valores)

    # ── Inicializar: mostrar trapezoidal ──
    for s in gauss_sliders:
        s.ax.set_visible(False)
    reposicionar_sliders()
    actualizar()

    plt.show()


# ─────────────────────────────────────────────────────────────────────────────
if __name__ == '__main__':
    crear_interfaz()
