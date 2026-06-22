from pymongo import MongoClient

client = MongoClient("mongodb://localhost:27017/")

db = client["Mercado360_DB"]

productos = db["productos"]
pedidos = db["pedidos"]
imagenes = db["imagenes"]
