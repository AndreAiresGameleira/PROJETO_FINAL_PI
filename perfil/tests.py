from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .models import Perfil

SENHA = 'Senha#12345'


def criar_usuario(username, tipo):
    usuario = User.objects.create_user(username, password=SENHA)
    Perfil.objects.create(usuario=usuario, tipo=tipo)
    return usuario


class AcessoTests(TestCase):
    def setUp(self):
        self.sol = criar_usuario('sol', 'solicitante')
        self.tec = criar_usuario('tec', 'tecnico')
        self.adm = criar_usuario('adm', 'administrador')

    def test_anonimo_vai_para_login(self):
        r = self.client.get(reverse('lista_usu'))
        self.assertRedirects(r, f"{reverse('login')}?next={reverse('lista_usu')}")

    def test_solicitante_nao_acessa_usuarios(self):
        self.client.login(username='sol', password=SENHA)
        self.assertEqual(self.client.get(reverse('lista_usu')).status_code, 403)

    def test_login_redireciona_por_perfil(self):
        casos = {'sol': 'lista_chamados', 'tec': 'lista_tecnico', 'adm': 'lista_administrador'}
        for username, destino in casos.items():
            self.client.logout()
            r = self.client.post(reverse('login'), {'username': username, 'password': SENHA})
            self.assertRedirects(r, reverse(destino), fetch_redirect_response=False)

    def test_senha_errada_nao_loga(self):
        r = self.client.post(reverse('login'), {'username': 'sol', 'password': 'errada'})
        self.assertEqual(r.status_code, 200)
        self.assertNotIn('_auth_user_id', self.client.session)

    def test_logout_exige_post(self):
        self.client.login(username='sol', password=SENHA)
        self.client.post(reverse('logout'))
        self.assertNotIn('_auth_user_id', self.client.session)


class UsuarioCrudTests(TestCase):
    def setUp(self):
        self.adm = criar_usuario('adm', 'administrador')
        self.client.login(username='adm', password=SENHA)

    def test_admin_cria_usuario_com_perfil(self):
        self.client.post(reverse('criar_usu'), {
            'username': 'novo', 'email': 'novo@x.com',
            'password1': 'Senha#98765', 'password2': 'Senha#98765',
            'tipo': 'tecnico', 'telefone': '', 'setor': 'TI',
        })
        novo = User.objects.get(username='novo')
        self.assertEqual(novo.perfil.tipo, 'tecnico')

    def test_admin_desativa_usuario(self):
        alvo = criar_usuario('alvo', 'solicitante')
        self.client.post(reverse('desativar_usu', args=[alvo.perfil.pk]))
        alvo.refresh_from_db()
        self.assertFalse(alvo.is_active)

    def test_admin_nao_desativa_a_si_mesmo(self):
        self.client.post(reverse('desativar_usu', args=[self.adm.perfil.pk]))
        self.adm.refresh_from_db()
        self.assertTrue(self.adm.is_active)