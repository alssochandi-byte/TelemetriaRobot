#!/usr/bin/env python3

import tkinter as tk
import subprocess
import os
import sqlite3
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from datetime import datetime

process_dict = {}

# ==============================
# CONFIGURACIÓN BD
# ==============================
DB_NAME = "telemetria.db"
TABLA = "Tel"
LIMITE = 50

# ==============================
# FUNCIÓN PARA ABRIR SCRIPTS INDIVIDUALES
# ==============================
def open_script(script_name):
    global process_dict

    if script_name in process_dict:
        if process_dict[script_name].poll() is None:
            return

    if os.path.exists(script_name):
        process_dict[script_name] = subprocess.Popen(["python3", script_name])
    else:
        print("No existe:", script_name)

# ==============================
# FUNCIÓN PARA OBTENER DATOS
# ==============================
def obtener_datos(columna):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    query = f"""
        SELECT received_at, {columna}
        FROM {TABLA}
        ORDER BY received_at DESC
        LIMIT {LIMITE}
    """

    cursor.execute(query)
    datos = cursor.fetchall()
    conn.close()

    tiempos = [datetime.fromisoformat(d[0]) for d in datos][::-1]
    valores = [d[1] for d in datos][::-1]

    return tiempos, valores

# ==============================
# FUNCIÓN MOSTRAR TODAS LAS GRÁFICAS
# ==============================
def mostrar_todas():

    fig, axs = plt.subplots(3, 2, figsize=(14, 10))
    fig.suptitle("Telemetría del Robot", fontsize=16)

    configuracion_fija = {
        "latitud": {"color": "blue", "ylim": (0.358100, 0.358500)},
        "longitud": {"color": "green", "ylim": (-78.1120, -78.1110)},
        "max_der_pos_vel": {"color": "black", "ylim": (0, 5)},
    }

    colores_auto = {
        "velocidad": "red",
        "pic_max_volt": "purple",
        "pic_min_volt": "orange",
        "max_der_pos_lat": "brown",
    }

    # SOLO 6 GRAFICAS PARA 2x3
    graficas = [
        ("latitud", "Latitud"),
        ("longitud", "Longitud"),
        ("velocidad", "Velocidad"),
        ("pic_max_volt", "Voltaje Máximo"),
        ("pic_min_volt", "Voltaje Mínimo"),
        ("max_der_pos_lat", "Máx Derivada Positiva Latitud"),
    ]

    axs_flat = axs.flatten()

    def update(frame):
        for i, (columna, titulo) in enumerate(graficas):
            ax = axs_flat[i]
            ax.clear()

            try:
                t, v = obtener_datos(columna)

                if not v:
                    ax.set_title(f"{titulo} (sin datos)")
                    ax.text(0.5, 0.5, "No hay datos", ha="center")
                    continue

                if columna in configuracion_fija:
                    config = configuracion_fija[columna]
                    ax.plot(t, v, color=config["color"])
                    ax.set_ylim(config["ylim"])
                else:
                    color_linea = colores_auto.get(columna, "blue")
                    ax.plot(t, v, color=color_linea)

                    min_val = min(v)
                    max_val = max(v)
                    rango = max_val - min_val

                    if rango == 0:
                        rango = 0.0001

                    margen = rango * 0.15
                    ax.set_ylim(min_val - margen, max_val + margen)

                ax.set_title(titulo)
                ax.tick_params(axis='x', rotation=45)
                ax.ticklabel_format(useOffset=False, style='plain', axis='y')

            except:
                ax.set_title(f"{titulo} (error)")
                ax.text(0.5, 0.5, "Error al cargar datos", ha="center")

        plt.tight_layout()

    ani = FuncAnimation(fig, update, interval=1000)
    plt.show()

# ==============================
# CIERRE
# ==============================
def close_all():
    for process in process_dict.values():
        if process.poll() is None:
            process.terminate()
    root.destroy()

# ==============================
# VENTANA PRINCIPAL
# ==============================
root = tk.Tk()
root.title("Sistema de Telemetria - Robot Movil")
root.geometry("1000x650")
root.configure(bg="#f8f6ff")

# ==============================
# TITULO
# ==============================
header = tk.Frame(root, bg="#a2d2ff", height=70)
header.pack(fill="x")

title = tk.Label(
    header,
    text="SISTEMA DE MONITOREO EN TIEMPO REAL",
    font=("Arial", 18),
    bg="#a2d2ff",
    fg="black"
)
title.pack(pady=20)

# ==============================
# BOTONES
# ==============================
main_frame = tk.Frame(root, bg="#f8f6ff")
main_frame.pack(pady=40)

buttons = [
    ("Longitud", "grafica_1_lon.py"),
    ("Latitud", "grafica_2_lat.py"),
    ("Velocidad", "grafica_3_vel.py"),
    ("Pico Maximo Voltaje", "grafica_4_pmax.py"),
    ("Pico Minimo Voltaje", "grafica_5_pmin.py"),
    ("Máxima Derivada Positiva Lat", "grafica_6_dplat.py"),
    ("Máxima Derivada Positiva Vel", "grafica_8_dpvel.py"),
]

row = 0
col = 0

for i, (text, script) in enumerate(buttons):
    btn = tk.Button(
        main_frame,
        text=text,
        font=("Arial", 12),
        bg="#f9c5d1",
        fg="black",
        width=30,
        height=2,
        command=lambda s=script: open_script(s)
    )

    if i == len(buttons) - 1 and len(buttons) % 2 != 0:
        btn.grid(row=row, column=0, columnspan=2, padx=20, pady=20)
    else:
        btn.grid(row=row, column=col, padx=20, pady=20)
        col += 1
        if col == 2:
            col = 0
            row += 1

# ==============================
# BOTÓN GENERAL
# ==============================
btn_all = tk.Button(
    root,
    text="VER TODAS LAS GRAFICAS",
    command=mostrar_todas,
    font=("Arial", 14),
    bg="#d8b4f8",
    fg="black",
    width=35,
    height=2
)
btn_all.pack(pady=20)

# ==============================
# PIE
# ==============================
footer = tk.Frame(root, bg="#e0e0e0", height=40)
footer.pack(fill="x", side="bottom")

status_label = tk.Label(
    footer,
    text="Sistema Activo",
    bg="#e0e0e0",
    fg="black",
    font=("Arial", 10)
)
status_label.pack(pady=5)

root.protocol("WM_DELETE_WINDOW", close_all)
root.mainloop()