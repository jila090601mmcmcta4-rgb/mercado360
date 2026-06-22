from django.db import models
import uuid


# =========================
# USUARIOS
# =========================
class Usuario(models.Model):
    nombre = models.CharField(max_length=100)
    apellidos = models.CharField(max_length=100)
    correo = models.EmailField(unique=True)
    telefono = models.CharField(max_length=10)
    password = models.CharField(max_length=255)
    fecha_registro = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.nombre


class Locatario(models.Model):
    propietario = models.CharField(max_length=100)
    nombre_puesto = models.CharField(max_length=100)
    categoria = models.CharField(max_length=100)
    ubicacion = models.CharField(max_length=100)
    correo = models.EmailField(unique=True)
    telefono = models.CharField(max_length=10)
    password = models.CharField(max_length=255)
    fecha_registro = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.nombre_puesto


class InicioSesion(models.Model):
    correo = models.EmailField()
    tipo_usuario = models.CharField(max_length=20)
    fecha_hora = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.correo


# =========================
# PRODUCTOS
# =========================
class Producto(models.Model):
    locatario = models.ForeignKey(
        Locatario,
        on_delete=models.CASCADE,
        related_name="productos"
    )
    nombre = models.CharField(max_length=100)
    descripcion = models.TextField()
    precio = models.DecimalField(max_digits=10, decimal_places=2)
    disponible = models.BooleanField(default=True)
    imagen = models.ImageField(upload_to='productos/', blank=True, null=True)
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    fecha_actualizacion = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.nombre


class ActividadProducto(models.Model):
    locatario = models.ForeignKey(Locatario, on_delete=models.CASCADE)
    producto = models.ForeignKey(Producto, on_delete=models.CASCADE, null=True, blank=True)
    accion = models.CharField(max_length=255)
    fecha = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.locatario.nombre_puesto} - {self.accion}"


# =========================
# PEDIDOS (CORREGIDO Y ÚNICO)
# =========================
class Pedido(models.Model):
    locatario = models.ForeignKey(Locatario, on_delete=models.CASCADE, null=True, blank=True)
    estado = models.CharField(max_length=20, default="pendiente")
    usuario = models.ForeignKey(Usuario, on_delete=models.CASCADE)
    nombre_usuario = models.CharField(max_length=100)  # 👈 ESTA LÍNEA ES CLAVE
    codigo = models.CharField(max_length=20)
    total = models.DecimalField(max_digits=10, decimal_places=2)
    fecha = models.DateTimeField()

class DetallePedido(models.Model):
    pedido = models.ForeignKey(
        Pedido,
        on_delete=models.CASCADE,
        related_name="detalles"
    )
    producto = models.ForeignKey(Producto, on_delete=models.CASCADE)
    cantidad = models.PositiveIntegerField(default=1)
    subtotal = models.DecimalField(max_digits=10, decimal_places=2)

    def __str__(self):
        return self.producto.nombre


# =========================
# CARRITO
# =========================
class Carrito(models.Model):
    usuario = models.ForeignKey(Usuario, on_delete=models.CASCADE)
    creado = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Carrito de {self.usuario.nombre}"


class CarritoItem(models.Model):
    carrito = models.ForeignKey(Carrito, on_delete=models.CASCADE, related_name="items")
    producto = models.ForeignKey(Producto, on_delete=models.CASCADE)
    cantidad = models.PositiveIntegerField(default=1)

    class Meta:
        unique_together = ('carrito', 'producto')

    def __str__(self):
        return f"{self.producto.nombre} x {self.cantidad}"