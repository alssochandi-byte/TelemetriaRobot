import sqlite3

import matplotlib.pyplot as plt

from matplotlib.animation import FuncAnimation

from datetime import datetime



# Conectar a SQLite

conexion = sqlite3.connect('telemetria.db')

cursor = conexion.cursor()



# Función para extraer los últimos 50 datos de longitud

def fetch_data():

    cursor.execute("""

        SELECT received_at, longitud

        FROM Tel

        WHERE device_id = 'rs485-lb-robot'

        ORDER BY id DESC

        LIMIT 50

    """)

    rows = cursor.fetchall()



    if not rows:

        return [], []



    fechas, longitudes = zip(*[

        (datetime.strptime(row[0], "%Y-%m-%d %H:%M:%S"), row[1])

        for row in rows

    ])



    return list(reversed(fechas)), list(reversed(longitudes))



# Crear la figura

fig, ax = plt.subplots()



# Función de actualización

def update(frame):

    fechas, longitudes = fetch_data()

    ax.clear()



    if fechas:

        ax.plot(fechas, longitudes, color="green", marker="o")

        ax.set_title('Longitud del Robot en Tiempo Real')

        ax.set_xlabel('Fecha y Hora')

        ax.set_ylabel('Longitud')

        ax.tick_params(axis='x', rotation=45)



        # 🔹 RANGO FIJO EXACTO

        ax.set_ylim(-78.1120, -78.1110)

        ax.yaxis.set_major_formatter(plt.FormatStrFormatter('%.6f'))



        plt.tight_layout()


# Animación 

ani = FuncAnimation(fig, update, interval=1000, cache_frame_data=False)

plt.show()

