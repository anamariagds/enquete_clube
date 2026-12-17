import json
import os
import re
from pathlib import Path

from django.conf import settings
from django.db import transaction
from django.db.models import Max
from django.http import HttpResponse, JsonResponse
from django.views.decorators.csrf import csrf_exempt

from .models import Voto

OPCOES = [
    "1 - Butter / Cherry / Olive / Oat",
    "2 - Rose / Pine / Wine / Pink",
    "3 - Rosa blush / Vinho / Verde oliva",
    "4 - Cherry + Matcha",
    "5 - Blue / Butter / Chocopie",
    "6 - Cosmic Latte / Sangria / Cornflower",
    "7 - Rosewater / Crimson Velvet / Coral",
    "8 - Rose + Sage",
]
MAX_VOTOS = 2


def normalizar(texto):
    return re.sub(r"\s+", " ", str(texto or "").strip()).lower()


def com_cors(resp):
    # Só necessário se o front ficar em outro domínio (ex.: Vercel).
    resp["Access-Control-Allow-Origin"] = os.environ.get("CORS_ORIGIN", "*")
    resp["Access-Control-Allow-Methods"] = "GET, POST, OPTIONS"
    resp["Access-Control-Allow-Headers"] = "Content-Type"
    return resp


def votos_vigentes():
    """Último envio de cada pessoa."""
    ids = Voto.objects.values("nome_chave").annotate(m=Max("id")).values("m")
    return Voto.objects.filter(id__in=ids)


def index(request):
    html = Path(settings.BASE_DIR, "frontend", "index.html").read_text(encoding="utf-8")
    return HttpResponse(html)


@csrf_exempt
def api_votos(request):
    if request.method == "OPTIONS":
        return com_cors(HttpResponse(status=204))

    if request.method == "GET":
        counts = {o: 0 for o in OPCOES}
        pessoas = 0
        minhas = None
        chave = normalizar(request.GET.get("nome"))
        for v in votos_vigentes():
            pessoas += 1
            escolhas = [p for p in (v.paleta_1, v.paleta_2) if p]
            for p in escolhas:
                if p in counts:
                    counts[p] += 1
            if chave and v.nome_chave == chave:
                minhas = escolhas
        return com_cors(JsonResponse({"ok": True, "pessoas": pessoas, "counts": counts, "minhas": minhas}))

    if request.method == "POST":
        try:
            dados = json.loads(request.body.decode("utf-8"))
        except (ValueError, UnicodeDecodeError):
            return com_cors(JsonResponse({"ok": False, "erro": "json"}, status=400))
        if not isinstance(dados, dict):
            return com_cors(JsonResponse({"ok": False, "erro": "json"}, status=400))
        nome = dados.get("nome")
        if not isinstance(nome, str) or not nome.strip():
            return com_cors(JsonResponse({"ok": False, "erro": "nome"}, status=400))
        nome = nome.strip()[:60]
        escolhas = []
        brutas = dados.get("escolhas")
        for e in brutas if isinstance(brutas, list) else []:
            if isinstance(e, str) and e in OPCOES and e not in escolhas:
                escolhas.append(e)
        escolhas = escolhas[:MAX_VOTOS]
        if not escolhas:
            return com_cors(JsonResponse({"ok": False, "erro": "escolhas"}, status=400))
        chave = normalizar(nome)
        # Cada pessoa vota uma única vez: o mesmo nome não pode ser reenviado.
        with transaction.atomic():
            if Voto.objects.filter(nome_chave=chave).exists():
                return com_cors(JsonResponse({"ok": False, "erro": "ja_votou"}, status=409))
            Voto.objects.create(
                nome=nome,
                nome_chave=chave,
                paleta_1=escolhas[0],
                paleta_2=escolhas[1] if len(escolhas) > 1 else "",
            )
        return com_cors(JsonResponse({"ok": True}))

    return com_cors(JsonResponse({"ok": False}, status=405))
