from django.urls import path
from . import views

urlpatterns = [

    path("contar-carrito/", views.contar_carrito, name="contar_carrito"),

    path('', views.login, name='login'),
    path('invitado/', views.entrar_invitado, name='entrar_invitado'),

    path('seleccion-registro/', views.seleccion_registro, name='seleccion_registro'),
    path('registro-usuario/', views.registro_usuario, name='registro_usuario'),
    path('registro-locatario/', views.registro_locatario, name='registro_locatario'),

    path('inicio/', views.inicio, name='inicio'),

    path('panel-locatario/', views.panel_locatario, name='panel_locatario'),

    path('producto/nuevo/', views.registrar_producto, name='registrar_producto'),
    path('producto/editar/<int:producto_id>/', views.editar_producto, name='editar_producto'),
    path('producto/eliminar/<int:producto_id>/', views.eliminar_producto, name='eliminar_producto'),

    path('buscar/', views.buscar, name='buscar'),

    path('puesto/<int:locatario_id>/', views.ver_puesto, name='ver_puesto'),

    path('agregar-carrito/<int:producto_id>/', views.agregar_carrito, name='agregar_carrito'),
    path('disminuir-carrito/<int:producto_id>/', views.disminuir_carrito, name='disminuir_carrito'),

    path('carrito/', views.carrito, name='carrito'),
    path('aumentar/<int:producto_id>/', views.aumentar, name='aumentar'),
    path('disminuir/<int:producto_id>/', views.disminuir, name='disminuir'),

    path('finalizar-compra/', views.finalizar_compra, name='finalizar_compra'),

    path('salir/', views.salir, name='salir'),

    path('pedidos/', views.pedidos_locatario, name='pedidos_locatario'),

    path('historial/', views.historial_actividad, name='historial_actividad'),

]