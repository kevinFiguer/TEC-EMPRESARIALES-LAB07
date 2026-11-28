from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone
from django.db.models import Count
from .models import Evento, Usuario, RegistroEvento
from .forms import EventoForm, UsuarioForm, RegistroEventoForm

def inicio(request):
    hoy = timezone.now().date()
    eventos = Evento.objects.all().order_by('fecha')
    usuarios = Usuario.objects.all()

    # --- CONSULTAS AVANZADAS ORM ---
    # 1. ¿Cuántos usuarios están registrados en cada evento específico?
    eventos_con_conteo = Evento.objects.annotate(
        total_inscritos=Count('registros')
    )

    # 2. ¿Cuántos eventos se están llevando a cabo este mes?
    eventos_este_mes = Evento.objects.filter(
        fecha__year=hoy.year,
        fecha__month=hoy.month
    )
    total_eventos_mes = eventos_este_mes.count()

    # 3. ¿Quiénes son los usuarios más activos en términos de participación en eventos?
    usuarios_mas_activos = Usuario.objects.annotate(
        num_participaciones=Count('participaciones')
    ).order_by('-num_participaciones')

    # 4. ¿Cuántos eventos ha organizado un usuario en particular? (Ejemplo o filtro por GET)
    usuario_id = request.GET.get('organizador_id')
    organizador_seleccionado = None
    cantidad_organizados = 0
    if usuario_id:
        organizador_seleccionado = get_object_or_404(Usuario, pk=usuario_id)
        cantidad_organizados = Evento.objects.filter(organizador=organizador_seleccionado).count()

    contexto = {
        'eventos': eventos,
        'usuarios': usuarios,
        'eventos_con_conteo': eventos_con_conteo,
        'eventos_este_mes': eventos_este_mes,
        'total_eventos_mes': total_eventos_mes,
        'usuarios_mas_activos': usuarios_mas_activos,
        'organizador_seleccionado': organizador_seleccionado,
        'cantidad_organizados': cantidad_organizados,
    }
    return render(request, 'eventos/inicio.html', contexto)

# --- CRUD USUARIOS ---
def crear_usuario(request):
    form = UsuarioForm(request.POST or None)
    if form.is_valid():
        form.save()
        return redirect('inicio')
    return render(request, 'eventos/formulario.html', {'form': form, 'titulo': 'Nuevo Usuario'})

# --- CRUD EVENTOS ---
def crear_evento(request):
    form = EventoForm(request.POST or None)
    if form.is_valid():
        form.save()
        return redirect('inicio')
    return render(request, 'eventos/formulario.html', {'form': form, 'titulo': 'Crear Nuevo Evento'})

def detalle_evento(request, pk):
    evento = get_object_or_404(Evento, pk=pk)
    registros = evento.registros.select_related('usuario').all()
    total_registrados = registros.count()
    return render(request, 'eventos/detalle_evento.html', {
        'evento': evento,
        'registros': registros,
        'total_registrados': total_registrados,
    })

def editar_evento(request, pk):
    evento = get_object_or_404(Evento, pk=pk)
    form = EventoForm(request.POST or None, instance=evento)
    if form.is_valid():
        form.save()
        return redirect('inicio')
    return render(request, 'eventos/formulario.html', {'form': form, 'titulo': 'Editar Evento'})

def eliminar_evento(request, pk):
    evento = get_object_or_404(Evento, pk=pk)
    evento.delete()
    return redirect('inicio')

# --- CRUD REGISTROS DE EVENTO ---
def registrar_en_evento(request):
    form = RegistroEventoForm(request.POST or None)
    if form.is_valid():
        form.save()
        return redirect('inicio')
    return render(request, 'eventos/formulario.html', {'form': form, 'titulo': 'Registrar Usuario en Evento'})

def editar_registro(request, pk):
    registro = get_object_or_404(RegistroEvento, pk=pk)
    form = RegistroEventoForm(request.POST or None, instance=registro)
    if form.is_valid():
        form.save()
        return redirect('detalle_evento', pk=registro.evento.pk)
    return render(request, 'eventos/formulario.html', {'form': form, 'titulo': 'Actualizar Registro'})

def eliminar_registro(request, pk):
    registro = get_object_or_404(RegistroEvento, pk=pk)
    evento_id = registro.evento.pk
    registro.delete()
    return redirect('detalle_evento', pk=evento_id)