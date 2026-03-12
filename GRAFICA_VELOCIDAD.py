import sqlite3

import matplotlib.pyplot as plt

from matplotlib.animation import FuncAnimation

from datetime import datetime



# Conectar a SQLite

conexion = sqlite3.connect('telemetria.db')

cursor = conexion.cursor()



# Función para extraer los últimos 50 datos de velocidad

def fetch_data():

    cursor.execute("""

        SELECT received_at, velocidad 

        FROM Tel

        WHERE device_id = 'rs485-lb-robot'

        ORDER BY id DESC

        LIMIT 50

    """)

    rows = cursor.fetchall()

    

    if not rows:

        return [], []



    # Convertir fecha a datetime

    fechas, velocidades = zip(*[

        (datetime.strptime(row[0], "%Y-%m-%d %H:%M:%S"), row[1])

        for row in rows

    ])

    return list(reversed(fechas)), list(reversed(velocidades))



# Crear la figura

fig, ax = plt.subplots()



# Función de actualización

def update(frame):

    fechas, velocidades = fetch_data()

    ax.clear()

    if fechas:

        ax.plot(fechas, velocidades, color="red", marker="o")

        ax.set_title('Velocidad del Robot en Tiempo Real')

        ax.set_xlabel('Fecha y Hora')

        ax.set_ylabel('Velocidad (m/s)')

        ax.tick_params(axis='x', rotation=45)

        plt.tight_layout()



# Animación: refresca cada segundo

ani = FuncAnimation(fig, update, interval=1000)

plt.show()



# Cerrar conexión

conexion.close()
