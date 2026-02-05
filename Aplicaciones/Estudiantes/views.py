from django.shortcuts import render, redirect, get_object_or_404
from .models import Estudiante, Tarea, Entrega
from django.contrib import messages
from django.utils import timezone
from datetime import datetime, timedelta
from django.core.mail import send_mail
from django.conf import settings
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout


def index1(request):
    return render(request, 'index1.html')

def index(request):
    estudiantes = Estudiante.objects.all()
    return render(request, 'index.html', {
        'estudiantes': estudiantes
    })


def crear_estudiante(request):
    if request.method == 'POST':
        nombre = request.POST.get('nombre')
        apellido = request.POST.get('apellido')
        email = request.POST.get('email')
        tipo_matricula = request.POST.get('tipo_matricula')

        Estudiante.objects.create(
            nombre=nombre,
            apellido=apellido,
            email=email,
            tipo_matricula=tipo_matricula
        )
        messages.success(request, f'Estudiante registrado correctamente  ok!!!!')

        return redirect('index')

    return render(request, 'crearEstudiante.html')



def editar_estudiante(request, id):
    estudiante = get_object_or_404(Estudiante, id=id)

    if request.method == 'POST':
        estudiante.nombre = request.POST.get('nombre')
        estudiante.apellido = request.POST.get('apellido')
        estudiante.email = request.POST.get('email')
        estudiante.tipo_matricula = request.POST.get('tipo_matricula')
        estudiante.save()
    
        messages.success(request, f'Editado correctamente  ok!!!!')

        return redirect('index')

    return render(request, 'editarEstudiante.html', {
        'estudiante': estudiante
    })


def eliminar_estudiante(request, id):
    estudiante = get_object_or_404(Estudiante, id=id)
    estudiante.delete()
    messages.success(request, f'Eliminado ok!!!!')
    return redirect('index')


def lista_tareas(request):
    tareas = Tarea.objects.all().order_by('-fecha_publicacion')
    return render(request, 'tarea.html', {
        'tareas': tareas
    })

def crear_tarea(request):
    if request.method == 'POST':
        curso = request.POST.get('curso')
        titulo = request.POST.get('titulo')
        descripcion = request.POST.get('descripcion')
        fecha_limite_str = request.POST.get('fecha_limite')

        try:
            fecha_limite = timezone.make_aware(datetime.fromisoformat(fecha_limite_str))
        except ValueError:
            messages.error(request, 'Fecha inválida.')
            return render(request, 'crearTarea.html')

        if fecha_limite.date() < timezone.now().date():
            messages.error(request, 'La fecha no puede ser anterior a la actual.')
            return render(request, 'crearTarea.html')
        elif fecha_limite.date() == timezone.now().date() and fecha_limite <= timezone.now() + timedelta(minutes=5):
            messages.error(request, 'La fecha límite debe ser al menos 5 minutos después de la hora actual.')
            return render(request, 'crearTarea.html')

        Tarea.objects.create(
            curso=curso,
            titulo=titulo,
            descripcion=descripcion,
            fecha_limite=fecha_limite
        )

        messages.success(request, f'Tarea Agregada correctamente  ok!!!!')

        return redirect('lista_tareas')

    return render(request, 'crearTarea.html')

def editar_tarea(request, id):
    tarea = get_object_or_404(Tarea, id=id)

    if request.method == 'POST':
        curso = request.POST.get('curso')
        titulo = request.POST.get('titulo')
        descripcion = request.POST.get('descripcion')
        fecha_limite_str = request.POST.get('fecha_limite')

        try:
            fecha_limite = timezone.make_aware(datetime.fromisoformat(fecha_limite_str))
        except ValueError:
            messages.error(request, 'Fecha inválida.')
            return render(request, 'editarTarea.html', {'tarea': tarea})

        if fecha_limite.date() < timezone.now().date():
            messages.error(request, 'La fecha no puede ser anterior a la actual.')
            return render(request, 'editarTarea.html', {'tarea': tarea})
        elif fecha_limite.date() == timezone.now().date() and fecha_limite <= timezone.now() + timedelta(minutes=5):
            messages.error(request, 'La fecha límite debe ser al menos 5 minutos después de la hora actual.')
            return render(request, 'editarTarea.html', {'tarea': tarea})

        tarea.curso = curso
        tarea.titulo = titulo
        tarea.descripcion = descripcion
        tarea.fecha_limite = fecha_limite
        tarea.save()

        messages.success(request, f' Tarea Editada correctamente  ok!!!!')

        return redirect('lista_tareas')

    return render(request, 'editarTarea.html', {
        'tarea': tarea
    })

def eliminar_tarea(request, id):
    tarea = get_object_or_404(Tarea, id=id)
    tarea.delete()
    messages.success(request, f'Eliminado ok!!!!')
    return redirect('lista_tareas')

def lista_entregas(request):
    entregas = Entrega.objects.all().select_related('estudiante', 'tarea')
    return render(request, 'entrega.html', {
        'entregas': entregas
    })

def crear_entrega(request):
    estudiantes = Estudiante.objects.all()
    tareas = Tarea.objects.all()

    if request.method == 'POST':
        estudiante_id = request.POST.get('estudiante')
        tarea_id = request.POST.get('tarea')
        archivo = request.FILES.get('archivo')

        estudiante = get_object_or_404(Estudiante, id=estudiante_id)
        tarea = get_object_or_404(Tarea, id=tarea_id)

        # Validaciones
        if Entrega.objects.filter(estudiante=estudiante, tarea=tarea).exists():
            messages.error(
                request,
                'Este estudiante ya realizó una entrega para esta tarea'
            )
            return render(request, 'crearEntrega.html', {
                'estudiantes': estudiantes,
                'tareas': tareas
            })

        if tarea.esta_vencida:
            messages.error(
                request,
                'No se puede entregar esta tarea porque está vencida'
            )
            return render(request, 'crearEntrega.html', {
                'estudiantes': estudiantes,
                'tareas': tareas
            })

        # Crear la entrega
        entrega = Entrega.objects.create(
            estudiante=estudiante,
            tarea=tarea,
            archivo=archivo,
            fecha_entrega=timezone.now()
        )

        # Enviar correo al estudiante
        try:
            subject = f'✅ Entrega Registrada: {tarea.titulo}'
            
            # Mensaje más claro
            message = f'''Hola {estudiante.nombre},

Tu entrega ha sido registrada exitosamente en el sistema EDUKATE.

📋 DETALLES DE LA ENTREGA:
• Tarea: {tarea.titulo}
• Curso: {tarea.curso}
• Fecha de entrega: {entrega.fecha_entrega.strftime("%d/%m/%Y %H:%M")}
• Estado: Pendiente de revisión

📅 Fecha límite original: {tarea.fecha_limite.strftime("%d/%m/%Y %H:%M")}

Se notificará al profesor sobre tu entrega para su revisión.

Gracias por completar tu tarea.

Saludos cordiales,
Sistema EDUKATE
---
Este es un mensaje automático, por favor no respondas a este correo.'''
            
            from_email = settings.DEFAULT_FROM_EMAIL
            recipient_list = [estudiante.email]
            
            # Enviar el correo
            send_mail(
                subject=subject,
                message=message,
                from_email=from_email,
                recipient_list=recipient_list,
                fail_silently=False  # Cambiado a False para ver errores
            )
            
            messages.success(request, f'Entrega registrada y correo enviado a {estudiante.email}')
            
        except Exception as e:
            # Si falla el correo, guardamos el error pero la entrega ya está creada
            print(f"Error enviando correo: {str(e)}")
            messages.warning(request, f'Entrega registrada, pero hubo un problema enviando el correo: {str(e)}')
        
        return redirect('lista_entregas')

    return render(request, 'crearEntrega.html', {
        'estudiantes': estudiantes,
        'tareas': tareas
    })

def editar_entrega(request, id):
    entrega = get_object_or_404(Entrega, id=id)
    estudiantes = Estudiante.objects.all()
    tareas = Tarea.objects.all()

    if request.method == 'POST':
        entrega.estudiante_id = request.POST.get('estudiante')
        entrega.tarea_id = request.POST.get('tarea')

        if request.FILES.get('archivo'):
            entrega.archivo = request.FILES.get('archivo')

        entrega.save()
        messages.success(request, f'Entrega Editada correctamente  ok!!!!')
        return redirect('lista_entregas')

    return render(request, 'editarEntrega.html', {
        'entrega': entrega,
        'estudiantes': estudiantes,
        'tareas': tareas
    })

def eliminar_entrega(request, id):
    entrega = get_object_or_404(Entrega, id=id)
    entrega.delete()
    messages.success(request, f'Eliminado ok!!!!')
    return redirect('lista_entregas')

def registro_view(request):
    if request.method == "POST":
        username = request.POST["username"]
        password = request.POST["password"]

        User.objects.create_user(username=username, password=password)
        return redirect("login")

    return render(request, "registro.html")


def login_view(request):
    if request.method == "POST":
        username = request.POST["username"]
        password = request.POST["password"]

        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            return redirect('index1')
        else:
            return render(request, "login.html", {"error": "Credenciales incorrectas"})

    return render(request, "login.html")



def home(request):
    return render(request, "index.html")


def logout_view(request):
    logout(request)
    
    return redirect('login')