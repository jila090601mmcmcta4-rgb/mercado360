from django.shortcuts import render, redirect
from mercado.models import Usuario, Locatario, InicioSesion, Producto

import base64  # 👈 AQUÍ VA

def login_view(request):

    mensaje = ""

    if request.method == "POST":

        correo = request.POST.get("correo")
        password = request.POST.get("password")

        usuario = Usuario.objects.filter(
            correo=correo,
            password=password
        ).first()

        locatario = Locatario.objects.filter(
            correo=correo,
            password=password
        ).first()

        if usuario:

            InicioSesion.objects.create(
                correo=correo,
                tipo_usuario="Usuario"
            )

            return redirect("inicio")

        elif locatario:

            InicioSesion.objects.create(
                correo=correo,
                tipo_usuario="Locatario"
            )

            return redirect("inicio")

        else:
            mensaje = "Correo o contraseña incorrectos"

    return render(request, "login.html", {"mensaje": mensaje})


def seleccion_registro(request):
    return render(request, "seleccion_registro.html")


def registro_usuario(request):

    mensaje = ""

    if request.method == "POST":

        nombre = request.POST.get("nombre")
        apellidos = request.POST.get("apellidos")
        correo = request.POST.get("correo")
        telefono = request.POST.get("telefono")
        password = request.POST.get("password")

        if not telefono.isdigit():
            mensaje = "El teléfono solo debe contener números"

        elif len(telefono) != 10:
            mensaje = "El teléfono debe tener 10 dígitos"

        elif Usuario.objects.filter(correo=correo).exists():
            mensaje = "Ese correo ya está registrado"

        else:

            Usuario.objects.create(
                nombre=nombre,
                apellidos=apellidos,
                correo=correo,
                telefono=telefono,
                password=password
            )

            return redirect("login")

    return render(
        request,
        "registro_usuario.html",
        {"mensaje": mensaje}
    )


def registro_locatario(request):

    mensaje = ""

    if request.method == "POST":

        propietario = request.POST.get("propietario")
        nombre_puesto = request.POST.get("nombre_puesto")
        categoria = request.POST.get("categoria")
        ubicacion = request.POST.get("ubicacion")
        correo = request.POST.get("correo")
        telefono = request.POST.get("telefono")
        password = request.POST.get("password")

        if not telefono.isdigit():
            mensaje = "El teléfono solo debe contener números"

        elif len(telefono) != 10:
            mensaje = "El teléfono debe tener 10 dígitos"

        elif Locatario.objects.filter(correo=correo).exists():
            mensaje = "Ese correo ya está registrado"

        else:

            Locatario.objects.create(
                propietario=propietario,
                nombre_puesto=nombre_puesto,
                categoria=categoria,
                ubicacion=ubicacion,
                correo=correo,
                telefono=telefono,
                password=password
            )

            return redirect("login")

    return render(
        request,
        "registro_locatario.html",
        {"mensaje": mensaje}
    )


def inicio(request):
    return render(request, "inicio.html")

