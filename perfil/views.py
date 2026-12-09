from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect

from .forms import LoginForm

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


# --- As funções abaixo continuam como estavam (serão trocadas na A5 e A6) ---

def lista_usuarios(request):
    return render(request, 'perfil/lista_usu.html', {})

def criar_usuario(request):
    return render(request, 'perfil/criar_usu.html', {})

def editar_usuario(request, pk):
    return render(request, 'perfil/editar_usu.html', {})

def desativar_usuario(request, pk):
    return render(request, 'perfil/desativar_usu.html', {})