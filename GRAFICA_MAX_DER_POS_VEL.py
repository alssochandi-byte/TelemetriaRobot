import sqlite3

import matplotlib.pyplot as plt

from matplotlib.animation import FuncAnimation

from datetime import datetime



conexion = sqlite3.connect('telemetria.db')

cursor = conexion.cursor()



def fetch_data():

    cursor.execute("""

        SELECT received_at, max_der_pos_vel

        FROM Tel

        WHERE device_id = 'rs485-lb-robot'

        ORDER BY id DESC

        LIMIT 50

    """)

    rows = cursor.fetchall()



    if not rows:

        return [], []



    fechas, valores = zip(*[

        (datetime.strptime(row[0], "%Y-%m-%d %H:%M:%S"), row[1])

        for row in rows

    ])



    return list(reversed(fechas)), list(reversed(valores))



fig, ax = plt.subplots()



def update(frame):

    fechas, valores = fetch_data()

    ax.clear()

    if fechas:

        ax.plot(fechas, valores, marker="o", color="black")  # color negro

        ax.set_title("Máxima Derivada Positiva de Velocidad")

        ax.set_xlabel("Fecha y Hora")

        ax.set_ylabel("ΔVel / Δt")

        ax.tick_params(axis='x', rotation=45)

        plt.tight_layout()



ani = FuncAnimation(fig, update, interval=1000, cache_frame_data=False)

plt.show()



conexion.close()
