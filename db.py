import mysql.connector

def conectar():

    conexion = mysql.connector.connect(
        host="localhost",
        user="root",
        password="",
        database="academico"
    )

    conexion.ping(
        reconnect=True,
        attempts=3,
        delay=2
    )

    return conexion