from django.db import models

class Usuario(models.Model):
    nombre = models.CharField(max_length=150)
    email = models.EmailField(unique=True)
    telefono = models.CharField(max_length=20, blank=True)

    def __str__(self):
        return self.nombre

class Evento(models.Model):
    titulo = models.CharField(max_length=200)
    descripcion = models.TextField()
    fecha = models.DateField()
    lugar = models.CharField(max_length=150)
    organizador = models.ForeignKey(
        Usuario,
        on_delete=models.CASCADE,
        related_name='eventos_organizados'
    )

    def __str__(self):
        return f"{self.titulo} ({self.fecha})"

class RegistroEvento(models.Model):
    evento = models.ForeignKey(
        Evento,
        on_delete=models.CASCADE,
        related_name='registros'
    )
    usuario = models.ForeignKey(
        Usuario,
        on_delete=models.CASCADE,
        related_name='participaciones'
    )
    fecha_registro = models.DateTimeField(auto_now_add=True)
    estado = models.CharField(
        max_length=20,
        choices=[('Confirmado', 'Confirmado'), ('Pendiente', 'Pendiente')],
        default='Confirmado'
    )

    class Meta:
        unique_together = ('evento', 'usuario')  # Evita doble registro al mismo evento

    def __str__(self):
        return f"{self.usuario.nombre} -> {self.evento.titulo}"