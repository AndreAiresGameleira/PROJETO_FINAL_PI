from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from .decorators import perfil_requerido
from .forms import LoginForm, PerfilForm, UsuarioCriarForm
from .models import Perfil

DESTINOS = {
    'solicitante': 'lista_chamados',
    'tecnico': 'lista_tecnico',
    'administrador': 'lista_administrador',
}


def destino_do_usuario(user):
    """Devolve o nome da URL inicial de cada tipo de perfil."""
    perfil = getattr(user, 'perfil', None)
    if perfil is None:
        return 'sem_perfil'
    return DESTINOS.get(perfil.tipo, 'sem_perfil')


def login_view(request):
    if request.user.is_authenticated:
        return redirect(destino_do_usuario(request.user))

    form = LoginForm(request, data=request.POST or None)
    if request.method == 'POST' and form.is_valid():
        login(request, form.get_user())
        return redirect(destino_do_usuario(form.get_user()))

    return render(request, 'perfil/login.html', {'form': form})


def logout_view(request):
    if request.method == 'POST':
        logout(request)
        return redirect('home')
    return render(request, 'perfil/logout.html')


@login_required
def painel(request):
    return redirect(destino_do_usuario(request.user))


@login_required
def sem_perfil(request):
    return render(request, 'chamados/sem_perfil.html')


@perfil_requerido(Perfil.Tipo.ADMINISTRADOR)
def lista_usuarios(request):
    perfis = Perfil.objects.select_related('usuario')
    return render(request, 'perfil/lista_usu.html', {'perfis': perfis})


@perfil_requerido(Perfil.Tipo.ADMINISTRADOR)
def criar_usuario(request):
    form = UsuarioCriarForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Usuário cadastrado.')
        return redirect('lista_usu')
    return render(request, 'perfil/criar_usu.html', {'form': form})


@perfil_requerido(Perfil.Tipo.ADMINISTRADOR)
def editar_usuario(request, pk):
    perfil = get_object_or_404(Perfil, pk=pk)
    form = PerfilForm(request.POST or None, instance=perfil)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Usuário atualizado.')
        return redirect('lista_usu')
    return render(request, 'perfil/editar_usu.html', {'form': form, 'perfil': perfil})


@perfil_requerido(Perfil.Tipo.ADMINISTRADOR)
def desativar_usuario(request, pk):
    perfil = get_object_or_404(Perfil, pk=pk)

    if perfil.usuario == request.user:
        messages.error(request, 'Você não pode desativar a si mesmo.')
        return redirect('lista_usu')

    if request.method == 'POST':
        perfil.usuario.is_active = False
        perfil.usuario.save(update_fields=['is_active'])
        messages.success(request, 'Usuário desativado.')
        return redirect('lista_usu')

    return render(request, 'perfil/desativar_usu.html', {'perfil': perfil})