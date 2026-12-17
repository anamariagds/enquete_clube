import json

from django.test import TestCase

from .models import Voto
from .views import OPCOES


class ApiVotosTests(TestCase):
    url = "/api/votos/"

    def votar(self, corpo, tipo="application/json"):
        dados = corpo if isinstance(corpo, str) else json.dumps(corpo)
        return self.client.post(self.url, data=dados, content_type=tipo)

    def test_voto_valido(self):
        r = self.votar({"nome": "Ana", "escolhas": [OPCOES[0], OPCOES[1]]})
        self.assertEqual(r.status_code, 200)
        self.assertEqual(Voto.objects.count(), 1)

    def test_nao_permite_reenviar_mesmo_nome(self):
        self.votar({"nome": "Ana", "escolhas": [OPCOES[0]]})
        r = self.votar({"nome": "  ANA ", "escolhas": [OPCOES[1]]})
        self.assertEqual(r.status_code, 409)
        self.assertEqual(r.json()["erro"], "ja_votou")
        self.assertEqual(Voto.objects.count(), 1)
        self.assertEqual(Voto.objects.get().paleta_1, OPCOES[0])

    def test_maximo_duas_e_sem_repetidas(self):
        self.votar({"nome": "Bia", "escolhas": [OPCOES[0], OPCOES[0], OPCOES[1], OPCOES[2]]})
        v = Voto.objects.get()
        self.assertEqual((v.paleta_1, v.paleta_2), (OPCOES[0], OPCOES[1]))

    def test_entradas_invalidas(self):
        self.assertEqual(self.votar("[1]").status_code, 400)
        self.assertEqual(self.votar("nao e json").status_code, 400)
        self.assertEqual(self.votar({"nome": {"a": 1}, "escolhas": [OPCOES[0]]}).status_code, 400)
        self.assertEqual(self.votar({"nome": "", "escolhas": [OPCOES[0]]}).status_code, 400)
        self.assertEqual(self.votar({"nome": "X", "escolhas": ["lixo"]}).status_code, 400)
        self.assertEqual(self.votar({"nome": "X", "escolhas": [["a"]]}).status_code, 400)
        self.assertEqual(self.votar({"nome": "X", "escolhas": "abc"}).status_code, 400)
        self.assertEqual(Voto.objects.count(), 0)

    def test_get_contagem_e_minhas(self):
        self.votar({"nome": "Ana", "escolhas": [OPCOES[3]]})
        d = self.client.get(self.url + "?nome=ana").json()
        self.assertEqual(d["pessoas"], 1)
        self.assertEqual(d["counts"][OPCOES[3]], 1)
        self.assertEqual(d["minhas"], [OPCOES[3]])
        self.assertIsNone(self.client.get(self.url + "?nome=outra").json()["minhas"])

    def test_post_texto_puro_funciona(self):
        r = self.votar({"nome": "Cris", "escolhas": [OPCOES[0]]}, tipo="text/plain")
        self.assertEqual(r.status_code, 200)

    def test_index(self):
        self.assertEqual(self.client.get("/").status_code, 200)
