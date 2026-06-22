from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse
from django.db.models import Q
from django.utils import timezone
from django.views.decorators.csrf import csrf_exempt
from datetime import datetime
from collections import defaultdict
import uuid

from .models import (
    Usuario,
    Locatario,
    Producto,
    Carrito,
    CarritoItem,
    Pedido,
    DetallePedido
)

# LOGIN
def login(request):
    if request.method == 'POST':
        correo = request.POST.get('correo').strip()
        password = request.POST.get('password').strip()

        # 🔵 INTENTA COMO USUARIO
        user = Usuario.objects.filter(correo=correo).first()

        if user:
            if user.password == password:
                request.session['usuario_id'] = user.id
                request.session['correo'] = user.correo
                request.session['tipo'] = 'usuario'

                return redirect('inicio')
            else:
                return render(request, 'login.html', {'error': 'Contraseña incorrecta'})

        # 🟡 SI NO ES USUARIO → INTENTA LOCATARIO
        loc = Locatario.objects.filter(correo=correo).first()

        if loc:
            if loc.password == password:
                request.session['locatario_id'] = loc.id
                request.session['correo'] = loc.correo
                request.session['tipo'] = 'locatario'

                return redirect('panel_locatario')
            else:
                return render(request, 'login.html', {'error': 'Contraseña incorrecta'})

        # 🔴 NO EXISTE EN NINGUNO
        return render(request, 'login.html', {
            'error': 'Usuario no existe'
        })

    return render(request, 'login.html')
# REGISTRO USUARIO
def registro_usuario(request):
    if request.method == "POST":
        Usuario.objects.create(
            nombre=request.POST.get("nombre"),
            apellidos=request.POST.get("apellidos"),
            correo=request.POST.get("correo"),
            telefono=request.POST.get("telefono"),
            password=request.POST.get("password")
        )
        return redirect("login")

    return render(request, "registro_usuario.html")


# REGISTRO LOCATARIO
def registro_locatario(request):
    if request.method == "POST":
        Locatario.objects.create(
            nombre_puesto=request.POST.get("nombre_puesto"),
            categoria=request.POST.get("categoria"),
            ubicacion=request.POST.get("ubicacion"),
            propietario=request.POST.get("propietario"),
            correo=request.POST.get("correo"),
            password=request.POST.get("password")
        )
        return redirect("login")

    return render(request, "registro_locatario.html")


def seleccion_registro(request):
    return render(request, "seleccion_registro.html")


# INVITADO
def entrar_invitado(request):
    request.session.flush()
    request.session["tipo"] = "invitado"
    return redirect("inicio")


# INICIO
def inicio(request):
    productos = Producto.objects.filter(disponible=True).order_by("-id")[:10]
    return render(request, "inicio.html", {"productos": productos})


# PANEL LOCATARIO
def panel_locatario(request):
    loc_id = request.session.get('locatario_id')

    print("SESSION:", loc_id)  # 👈 AGREGA ESTO

    if not loc_id:
        return redirect('login')

    loc = Locatario.objects.get(id=loc_id)

    productos = Producto.objects.filter(locatario=loc)

    return render(request, 'panel_locatario.html', {
        'locatario': loc,
        'productos': productos
    })

from .models import Producto
import base64

def subir_producto(request):
    if request.method == "POST":

        nombre = request.POST.get("nombre")
        descripcion = request.POST.get("descripcion")
        precio = request.POST.get("precio")
        imagen = request.FILES.get("imagen")
        print(imagen)
        print("SESSION:", request.session.get('locatario_id'))
        imagen_base64 = None

        from .models import Producto
import base64


# PRODUCTO

def registrar_producto(request):
    locatario_id = request.session.get('locatario_id')

    if not locatario_id:
        return redirect('login')  # 🔥 evita el error

    loc = Locatario.objects.get(id=locatario_id)

    if request.method == 'POST':
        nombre = request.POST['nombre']
        descripcion = request.POST['descripcion']
        precio = request.POST['precio']
        imagen = request.FILES.get('imagen')

        Producto.objects.create(
            nombre=nombre,
            descripcion=descripcion,
            precio=precio,
            imagen=imagen,
            locatario=loc
        )

        return redirect('panel_locatario')

    return render(request, 'registrar_producto.html')

def editar_producto(request, producto_id):
    producto = Producto.objects.get(id=producto_id)

    if request.method == 'POST':
        producto.nombre = request.POST['nombre']
        producto.descripcion = request.POST['descripcion']
        producto.precio = request.POST['precio']

        # 🔥 ESTO ES LA CLAVE
        if request.FILES.get('imagen'):
            producto.imagen = request.FILES.get('imagen')

        producto.disponible = 'disponible' in request.POST

        producto.save()

        return redirect('panel_locatario')

    return render(request, 'editar_producto.html', {'producto': producto})


def eliminar_producto(request, producto_id):
    producto = get_object_or_404(Producto, id=producto_id)
    producto.delete()
    return redirect("panel_locatario")


# BUSCAR
def buscar(request):
    query = request.GET.get("q", "")

    productos = Producto.objects.filter(
        Q(nombre__icontains=query) |
        Q(descripcion__icontains=query) |
        Q(locatario__nombre_puesto__icontains=query)
    ).distinct()

    return render(request, "buscar.html", {
        "productos": productos,
        "query": query
    })


# CARRITO AGREGAR
def agregar_carrito(request, producto_id):
    producto = Producto.objects.get(id=producto_id)

    if request.session.get("tipo") == "usuario":

        usuario = Usuario.objects.get(correo=request.session["correo"])

        carrito, _ = Carrito.objects.get_or_create(usuario=usuario)

        item, created = CarritoItem.objects.get_or_create(
            carrito=carrito,
            producto=producto
        )

        if created:
            item.cantidad = 1
        else:
            item.cantidad += 1

        item.save()

        return JsonResponse({"cantidad": item.cantidad})

    # invitado
    carrito = request.session.get("carrito", {})
    pid = str(producto_id)
    carrito[pid] = carrito.get(pid, 0) + 1
    request.session["carrito"] = carrito

    return JsonResponse({"cantidad": carrito[pid]})


# CARRITO DISMINUIR (AJAX)
def disminuir_carrito(request, producto_id):

    if request.session.get("tipo") == "usuario":

        usuario = Usuario.objects.get(correo=request.session["correo"])
        carrito, _ = Carrito.objects.get_or_create(usuario=usuario)

        item = CarritoItem.objects.filter(
            carrito=carrito,
            producto_id=producto_id
        ).first()

        if item:
            if item.cantidad > 1:
                item.cantidad -= 1
                item.save()
                cantidad = item.cantidad
            else:
                item.delete()
                cantidad = 0
        else:
            cantidad = 0

        return JsonResponse({"cantidad": cantidad})

    carrito = request.session.get("carrito", {})
    pid = str(producto_id)

    if pid in carrito:
        carrito[pid] -= 1
        if carrito[pid] <= 0:
            del carrito[pid]

    request.session["carrito"] = carrito

    return JsonResponse({"cantidad": carrito.get(pid, 0)})


# CARRITO VISTA
def carrito(request):

    if request.session.get("tipo") == "usuario":

        usuario = Usuario.objects.get(correo=request.session["correo"])
        carrito, _ = Carrito.objects.get_or_create(usuario=usuario)

        items = carrito.items.all()

        total = sum(i.producto.precio * i.cantidad for i in items)

        return render(request, "carrito.html", {
            "items": items,
            "total": total,
            "es_invitado": False
        })

    carrito_sesion = request.session.get("carrito", {})

    items = []
    total = 0

    for pid, cantidad in carrito_sesion.items():
        try:
            producto = Producto.objects.get(id=int(pid))
            subtotal = producto.precio * cantidad
            total += subtotal

            items.append({
                "producto": producto,
                "cantidad": cantidad,
                "subtotal": subtotal
            })
        except Producto.DoesNotExist:
            pass

    return render(request, "carrito.html", {
        "items": items,
        "total": total,
        "es_invitado": True
    })


# VER PUESTO
def ver_puesto(request, locatario_id):

    locatario = get_object_or_404(
        Locatario,
        id=locatario_id
    )

    productos = Producto.objects.filter(
        locatario=locatario
    )

    return render(request, "puesto.html", {
        "locatario": locatario,
        "productos": productos
    })


# AUMENTAR
def aumentar(request, producto_id):

    if request.session.get("tipo") != "usuario":
        return redirect("login")

    usuario = Usuario.objects.get(correo=request.session["correo"])
    carrito = Carrito.objects.get(usuario=usuario)

    item = CarritoItem.objects.get(
        carrito=carrito,
        producto_id=producto_id
    )

    item.cantidad += 1
    item.save()

    return redirect("carrito")


# DISMINUIR (REDIRECT)
def disminuir(request, producto_id):

    if request.session.get("tipo") != "usuario":
        return redirect("login")

    usuario = Usuario.objects.get(correo=request.session["correo"])
    carrito = Carrito.objects.get(usuario=usuario)

    item = CarritoItem.objects.get(
        carrito=carrito,
        producto_id=producto_id
    )

    if item.cantidad > 1:
        item.cantidad -= 1
        item.save()
    else:
        item.delete()

    return redirect("carrito")


# FINALIZAR COMPRA

@csrf_exempt
def finalizar_compra(request):

    if request.session.get("tipo") != "usuario":
        return JsonResponse({"error": "Solo usuarios pueden comprar"})

    usuario = Usuario.objects.get(
        correo=request.session["correo"]
    )

    carrito, _ = Carrito.objects.get_or_create(
        usuario=usuario
    )

    items = carrito.items.all()

    if not items:
        return JsonResponse({"error": "Carrito vacío"})

    pedidos_creados = []

    agrupados = defaultdict(list)

    for item in items:
        agrupados[item.producto.locatario].append(item)

    ahora = timezone.now()

    for locatario, productos in agrupados.items():

        codigo = str(uuid.uuid4()).split("-")[0].upper()

        total = sum(
            p.producto.precio * p.cantidad
            for p in productos
        )

        pedido = Pedido.objects.create(
            usuario=usuario,
            locatario=locatario,
            nombre_usuario=usuario.nombre,
            codigo=codigo,
            total=total,
            fecha=ahora
        )

        for p in productos:

            DetallePedido.objects.create(
                pedido=pedido,
                producto=p.producto,
                cantidad=p.cantidad,
                subtotal=p.producto.precio * p.cantidad
            )

        pedidos_creados.append({
    "codigo": codigo,
    "locatario": locatario.nombre_puesto,
    "ubicacion": locatario.ubicacion
})
        items.delete()

    return JsonResponse({
        "pedidos": pedidos_creados,
        "fecha": ahora.strftime("%Y-%m-%d"),
        "hora": ahora.strftime("%H:%M:%S")
    })

# CONTADOR
def contar_carrito(request):

    if request.session.get("tipo") == "usuario":
        usuario = Usuario.objects.get(correo=request.session["correo"])
        carrito, _ = Carrito.objects.get_or_create(usuario=usuario)
        total = sum(i.cantidad for i in carrito.items.all())
        return JsonResponse({"cantidad": total})

    carrito = request.session.get("carrito", {})
    return JsonResponse({"cantidad": sum(carrito.values())})


# SALIR
def salir(request):
    request.session.flush()
    return redirect("login")

def pedidos_locatario(request):

    if request.session.get("tipo") != "locatario":
        return redirect("login")

    locatario = Locatario.objects.get(
        correo=request.session["correo"]
    )

    pedidos = Pedido.objects.filter(
        locatario=locatario
    ).order_by("-id")

    return render(request, "pedidos_locatario.html", {
        "pedidos": pedidos
    })

def historial_actividad(request):

    if request.session.get("tipo") != "locatario":
        return redirect("login")

    locatario = Locatario.objects.get(
        correo=request.session["correo"]
    )

    pedidos = Pedido.objects.filter(
        locatario=locatario
    ).order_by("-id")

    return render(
        request,
        "historial_actividad.html",
        {
            "pedidos": pedidos
        }
    )