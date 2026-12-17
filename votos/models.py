from django.db import models


class Voto(models.Model):
    """Cada envio de voto vira uma linha (histórico completo).

    O voto vigente de cada pessoa é o envio mais recente com o mesmo nome_chave.
    """

    criado_em = models.DateTimeField(auto_now_add=True)
    nome = models.CharField(max_length=60)
    nome_chave = models.CharField(max_length=60, db_index=True)
    paleta_1 = models.CharField(max_length=60)
    paleta_2 = models.CharField(max_length=60, blank=True)

    class Meta:
        ordering = ["-id"]

    def __str__(self):
        return f"{self.nome}: {self.paleta_1} | {self.paleta_2}"
