from django.db import models
from django.core.validators import FileExtensionValidator
from django.utils import timezone


class Estudiante(models.Model):
    TIPOS_MATRICULA = [
        ('ORDINARIA', 'Ordinaria'),
        ('EXTRAORDINARIA', 'Extraordinaria'),
        ('ESPECIAL', 'Especial'),
    ]

    nombre = models.CharField(max_length=100)
    apellido = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    tipo_matricula = models.CharField(
        max_length=20,
        choices=TIPOS_MATRICULA
    )
    fecha_registro = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.nombre} {self.apellido}"
class Tarea(models.Model):
    curso = models.CharField(max_length=100)
    titulo = models.CharField(max_length=150)
    descripcion = models.TextField()
    fecha_publicacion = models.DateTimeField(auto_now_add=True)
    fecha_limite = models.DateTimeField()

    def __str__(self):
        return f"{self.titulo} - {self.curso}"

    @property
    def esta_vencida(self):
        return timezone.now() > self.fecha_limite
class Entrega(models.Model):
    estudiante = models.ForeignKey(
        Estudiante,
        on_delete=models.CASCADE,
        related_name='entregas'
    )
    tarea = models.ForeignKey(
        Tarea,
        on_delete=models.CASCADE,
        related_name='entregas'
    )
    archivo = models.FileField(
        upload_to='entregas/',
        validators=[
            FileExtensionValidator(
                allowed_extensions=['pdf', 'docx']
            )
        ]
    )
    fecha_entrega = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('estudiante', 'tarea')
        verbose_name = 'Entrega'
        verbose_name_plural = 'Entregas'

    def __str__(self):
        return f"{self.estudiante} - {self.tarea}"

    @property
    def fuera_de_tiempo(self):

        return self.fecha_entrega > self.tarea.fecha_limite
