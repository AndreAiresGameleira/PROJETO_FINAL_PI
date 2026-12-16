from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse
from perfil.models import Perfil
from .models import Chamado

# Create your tests here

class ChamadoTests(TestCase):
    def setUp(self):
        self.sol = User.objects.create_user('sol', password='secret~+removed#secret~+removed')
        self.tec = User.objects.create_user('tec', password='secret~+removed#secret~+removed')
        Perfil.objects.create(usuario=self.sol, tipo='solicitante')
        Perfil.objects.create(usuario=self.tec, tipo='tecnico')
        self.chamado = Chamado.objects.create(titulo='t', descricao='d', solicitante=self.sol)

    def test_tecnico_assume_chamado(self):
        self.client.login(username='tec', password='secret~+removed#secret~+removed')
        self.client.post(reverse('assumir_chamado', args=[self.chamado.pk]))
        self.chamado.refresh_from_db()
        self.assertEqual(self.chamado.responsavel, self.tec)
        self.assertEqual(self.chamado.status, 'em_andamento')

    def test_solicitante_nao_ve_chamado_de_outro(self):
        outro = User.objects.create_user('outro', password='secret~+removed#secret~+removed')
        Perfil.objects.create(usuario=outro, tipo='solicitante')
        self.client.login(username='outro', password='secret~+removed#secret~+removed')
        r = self.client.get(reverse('detalhe_chamado', args=[self.chamado.pk]))
        self.assertEqual(r.status_code, 404)
