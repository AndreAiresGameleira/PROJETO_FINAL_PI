from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.db import transaction

from .models import Perfil


class PerfilForm(forms.ModelForm):
    """Usado para EDITAR o perfil de um usuário que já existe."""

    class Meta:
        model = Perfil
        fields = ['tipo', 'telefone', 'setor']


class UsuarioCriarForm(UserCreationForm):
    """Cria o usuário (com senha) e o Perfil dele numa tacada só."""

    tipo = forms.ChoiceField(label='Tipo', choices=Perfil.Tipo.choices)
    telefone = forms.CharField(label='Telefone', max_length=20, required=False)
    setor = forms.CharField(label='Setor', max_length=100, required=False)

    class Meta(UserCreationForm.Meta):
        model = get_user_model()
        fields = ('username', 'email')

    @transaction.atomic
    def save(self, commit=True):
        usuario = super().save(commit=True)
        Perfil.objects.create(
            usuario=usuario,
            tipo=self.cleaned_data['tipo'],
            telefone=self.cleaned_data['telefone'],
            setor=self.cleaned_data['setor'],
        )
        return usuario


class LoginForm(AuthenticationForm):
    username = forms.CharField(
        label='Usuário',
        widget=forms.TextInput(attrs={
            'placeholder': 'Digite seu usuário'
        })
    )

    password = forms.CharField(
        label='Senha',
        widget=forms.PasswordInput(attrs={
            'placeholder': 'Digite sua senha'
        })
    )