from django.contrib import messages
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from perfil.decorators import perfil_requerido
from perfil.models import Perfil

from .forms import ChamadoForm, ComentarioForm
from .models import Chamado

SOLICITANTE = Perfil.Tipo.SOLICITANTE
TECNICO = Perfil.Tipo.TECNICO
ADMIN = Perfil.Tipo.ADMINISTRADOR

def lista_chamados(request):
    return render(request, 'chamados/lista_solicitante.html', {})

def lista_tecnico(request):
    return render(request, 'chamados/lista_tecnico.html', {})

def lista_administrador(request):
    return render(request, 'chamados/lista_administrador.html', {})

def criar_chamado(request):
    return render(request, 'chamados/criar_chamado.html', {})

def detalhe_chamado(request, pk):
    return render(request, 'chamados/detalhe_chamado.html', {})

def detalhe_chamado_tecnico(request, pk):
    return render(request, 'chamados/detalhe_chamado_tecnico.html', {})

def detalhe_chamado_admin(request, pk):
    return render(request, 'chamados/detalhe_chamado_admin.html', {})

def adicionar_comentario(request, pk):
    return redirect('detalhe_chamado', pk=pk)

def adicionar_comentario_tecnico(request, pk):
    return redirect('detalhe_chamado_tecnico', pk=pk)

def adicionar_comentario_admin(request, pk):
    return redirect('detalhe_chamado_admin', pk=pk)

def assumir_chamado(request, pk):
    return redirect('lista_tecnico')

def atualizar_status(request, pk):
    return redirect('detalhe_chamado_tecnico', pk=pk)

@perfil_requerido(SOLICITANTE)
def lista_chamados(request):
    chamados = Chamado.objects.filter(solicitante=request.user)
    return render(request, 'chamados/lista_solicitante.html', {'chamados': chamados})


@perfil_requerido(TECNICO)
def lista_tecnico(request):
    return render(request, 'chamados/lista_tecnico.html', {
        'chamados_disponiveis': Chamado.objects.filter(
            status=Chamado.Status.ABERTO, responsavel__isnull=True),
        'meus_chamados': Chamado.objects.filter(responsavel=request.user),
    })


@perfil_requerido(ADMIN)
def lista_administrador(request):
    chamados = Chamado.objects.select_related('solicitante', 'responsavel')
    return render(request, 'chamados/lista_administrador.html', {'chamados': chamados})

@perfil_requerido(SOLICITANTE)
def criar_chamado(request):
    form = ChamadoForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        chamado = form.save(commit=False)
        chamado.solicitante = request.user
        chamado.save()
        messages.success(request, 'Chamado cadastrado.')
        return redirect('detalhe_chamado', pk=chamado.pk)
    return render(request, 'chamados/criar_chamado.html', {'form': form})

def _detalhe(request, template, chamado, **extra):
    return render(request, template, {
        'chamado': chamado,
        'comentarios': chamado.comentarios.select_related('autor'),
        'form': ComentarioForm(),
        **extra,
    })


def _chamado_do_tecnico(request, pk):
    """Técnico só enxerga chamados livres ou assumidos por ele."""
    visiveis = Chamado.objects.filter(Q(responsavel=request.user) | Q(responsavel__isnull=True))
    return get_object_or_404(visiveis, pk=pk)


@perfil_requerido(SOLICITANTE)
def detalhe_chamado(request, pk):
    chamado = get_object_or_404(Chamado, pk=pk, solicitante=request.user)
    editavel = chamado.status == Chamado.Status.ABERTO and chamado.responsavel_id is None
    return _detalhe(request, 'chamados/detalhe_chamado.html', chamado,
                    pode_editar=editavel, pode_excluir=editavel)


@perfil_requerido(TECNICO)
def detalhe_chamado_tecnico(request, pk):
    chamado = _chamado_do_tecnico(request, pk)
    return _detalhe(request, 'chamados/detalhe_chamado_tecnico.html', chamado,
                    pode_gerenciar=chamado.responsavel_id == request.user.id)


@perfil_requerido(ADMIN)
def detalhe_chamado_admin(request, pk):
    chamado = get_object_or_404(Chamado, pk=pk)
    return _detalhe(request, 'chamados/detalhe_chamado_admin.html', chamado, pode_excluir=True)