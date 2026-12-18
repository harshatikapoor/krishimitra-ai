import json
from .i18n import table
from .models import LANGUAGES

def language(request):
    lang = getattr(request, "lang", "en")
    return {"lang": lang, "LANGS": LANGUAGES, "TR_JSON": json.dumps(table(lang), ensure_ascii=False)}