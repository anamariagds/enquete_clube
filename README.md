# Votação de paletas 2027 (Django + SQLite)

Backend simples que guarda os votos do clube. O front (`frontend/index.html`) é o mesmo da versão anterior,
só com o endereço da API trocado para `/api/votos/`.

## Rodar no seu computador
    pip install -r requirements.txt
    python manage.py migrate
    python manage.py createsuperuser      # para entrar no /admin/
    python manage.py runserver
Abra http://127.0.0.1:8000/ para votar e http://127.0.0.1:8000/admin/ para ver o histórico.

## Como os votos são guardados
- Tabela `Voto`: **uma linha por envio** (data/hora, nome, paleta 1, paleta 2). Trocas de voto ficam no histórico.
- O voto vigente de cada pessoa é o envio mais recente com o mesmo nome (sem diferenciar maiúsculas/minúsculas).
- No `/admin/`, selecione linhas e use a ação **"Baixar selecionados em CSV"** para abrir no Excel/Sheets.
- O arquivo do banco é `db.sqlite3` (copie para fazer backup).

## Publicar (precisa de disco que não apague)
SQLite grava num arquivo, então escolha uma hospedagem com disco persistente (PythonAnywhere, Render com disk, Railway com volume...).
O Vercel **não serve** para o backend, porque o disco dele é apagado a cada execução.

Variáveis de ambiente em produção:
- `SECRET_KEY`: texto longo e aleatório
- `DEBUG=0`
- `ALLOWED_HOSTS=seu-dominio.com`
- `DB_PATH`: caminho do arquivo no disco persistente (opcional)
- `CORS_ORIGIN`: só se o front ficar em outro domínio, ex.: `https://sua-pagina.vercel.app`

Comandos de deploy: `python manage.py migrate` e `python manage.py collectstatic --noinput`;
servidor: `gunicorn config.wsgi`.

## Front em outro domínio (ex.: Vercel)
Em `frontend/index.html`, troque `var ENDPOINT="/api/votos/";` pela URL completa da API,
ex.: `https://seu-app.pythonanywhere.com/api/votos/`, e defina `CORS_ORIGIN` no backend.
