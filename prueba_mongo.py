from pymongo import MongoClient
from pymongo.errors import ConnectionFailure

def probar_conexion():
    # 1. Definimos la ruta de conexión a nuestro servidor local
    URI = "mongodb://localhost:27017/"

    try:
        # 2. Intentamos conectar con un tiempo de espera de 3 segundos
        cliente = MongoClient(URI, serverSelectionTimeoutMS=3000)

        # 3. Forzamos una llamada al servidor con el comando "ping"
        cliente.admin.command('ping')
        print("¡Éxito! MongoDB está activo y listo para recibir los JSON del Mercado.")

        # 4. Verificamos que nuestra base de datos exista
        db = cliente['ConectaMercado360_DB']
        colecciones = db.list_collection_names()
        print(f"Colecciones encontradas: {colecciones}")

    except ConnectionFailure:
        print("Error: No se pudo conectar a MongoDB. Verifica que el servicio esté corriendo en PowerShell.")

# Ejecutamos la prueba
probar_conexion()