import csv

from django.contrib import admin
from django.http import HttpResponse

from .models import Voto


@admin.action(description="Baixar selecionados em CSV")
def exportar_csv(modeladmin, request, queryset):
    resp = HttpResponse(content_type="text/csv; charset=utf-8")
    resp["Content-Disposition"] = 'attachment; filename="votos.csv"'
    resp.write("\ufeff")
    w = csv.writer(resp)
    w.writerow(["Data e hora", "Nome", "Paleta 1", "Paleta 2"])
    for v in queryset.order_by("id"):
        w.writerow([v.criado_em.strftime("%d/%m/%Y %H:%M:%S"), v.nome, v.paleta_1, v.paleta_2])
    return resp


@admin.register(Voto)
class VotoAdmin(admin.ModelAdmin):
    list_display = ("criado_em", "nome", "paleta_1", "paleta_2")
    list_filter = ("paleta_1", "paleta_2")
    search_fields = ("nome",)
    actions = [exportar_csv]
