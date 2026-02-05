from django.urls import path
from . import views

urlpatterns = [
    path('', views.index1, name='index1'),
    path('estudiantes/', views.index, name='index'),
    path('crear/', views.crear_estudiante, name='crear_estudiante'),
    path('editar/<int:id>/', views.editar_estudiante, name='editar_estudiante'),
    path('eliminar/<int:id>/', views.eliminar_estudiante, name='eliminar_estudiante'),

    path('tareas/', views.lista_tareas, name='lista_tareas'),
    path('tareas/crear/', views.crear_tarea, name='crear_tarea'),
    path('tareas/editar/<int:id>/', views.editar_tarea, name='editar_tarea'),
    path('tareas/eliminar/<int:id>/', views.eliminar_tarea, name='eliminar_tarea'),

    path('entregas/', views.lista_entregas, name='lista_entregas'),
    path('entregas/crear/', views.crear_entrega, name='crear_entrega'),
    path('entregas/editar/<int:id>/', views.editar_entrega, name='editar_entrega'),
    path('entregas/eliminar/<int:id>/', views.eliminar_entrega, name='eliminar_entrega'),

    path('login/', views.login_view, name='login'),
    path('registro/', views.registro_view, name='registro'),
    path('logout/', views.logout_view, name='logout'),
]


