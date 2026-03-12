import sqlite3

import matplotlib.pyplot as plt

from matplotlib.animation import FuncAnimation

from datetime import datetime



# Conectar a SQLite

conexion = sqlite3.connect('telemetria.db')

cursor = conexion.cursor()



# Función para extraer los últimos 50 datos de latitud

def fetch_data():

    cursor.execute("""

        SELECT received_at, latitud 

        FROM Tel

        WHERE device_id = 'rs485-lb-robot'

        ORDER BY id DESC

        LIMIT 50

    """)

    rows = cursor.fetchall()

    

    if not rows:

        return [], []



    fechas, latitudes = zip(*[

        (datetime.strptime(row[0], "%Y-%m-%d %H:%M:%S"), row[1])

        for row in rows

    ])

    return list(reversed(fechas)), list(reversed(latitudes))



# Crear figura

fig, ax = plt.subplots()



def update(frame):

    fechas, latitudes = fetch_data()

    ax.clear()



    if fechas:

        ax.plot(fechas, latitudes, color="blue", marker="o")

        ax.set_title('Latitud del Robot en Tiempo Real')

        ax.set_xlabel('Fecha y Hora')

        ax.set_ylabel('Latitud')

        ax.tick_params(axis='x', rotation=45)



        # 🔹 AUTOESCALA SOLO CON LOS DATOS (SIN 0)

        min_val = min(latitudes)

        max_val = max(latitudes)

        rango = max_val - min_val



        if rango == 0:

            rango = 0.0001



        margen = rango * 0.15  # pequeño margen

        ax.set_ylim(min_val - margen, max_val + margen)



        # Desactivar offset automático (evita que aparezca 0)

        ax.ticklabel_format(useOffset=False, style='plain', axis='y')



        plt.tight_layout()



ani = FuncAnimation(fig, update, interval=1000)
