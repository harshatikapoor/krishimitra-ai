from django.utils import translation
from .i18n import translate_html

class LanguageMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        profile = getattr(request.user, "profile", None)
        lang = profile.language if profile else request.session.get("lang", "en")
        request.lang = lang
        translation.activate(lang)   # Django's own messages (e.g. password rules) also switch
        response = self.get_response(request)
        if lang != "en" and not response.streaming and "text/html" in response.get("Content-Type", ""):
            response.content = translate_html(response.content.decode("utf-8"), lang).encode("utf-8")
            response["Content-Length"] = len(response.content)
        translation.deactivate()
        return response