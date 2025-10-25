from flask import Flask
from threading import Thread

# Crea una aplicación Flask
app = Flask('')

# Define la ruta principal (la que visitará UptimeRobot)
@app.route('/')
def home():
    return "Bot está funcionando 24/7"

# Función para ejecutar el servidor Flask en segundo plano
def run():
  app.run(host='0.0.0.0',port=8080)

# Función principal que inicia el 'keep-alive'
def keep_alive():
    t = Thread(target=run)
    t.start()

# NOTA: Debes instalar la librería 'Flask' en Replit si no la tienes.
# Haz clic en 'Packages' (el icono del paquete) e instala 'Flask'.