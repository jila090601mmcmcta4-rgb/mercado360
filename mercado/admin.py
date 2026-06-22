from django.contrib import admin
from .models import Usuario, Locatario, InicioSesion

admin.site.register(Usuario)
admin.site.register(Locatario)
admin.site.register(InicioSesion)
