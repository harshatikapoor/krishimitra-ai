import json
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from accounts.views import get_profile
from analysis import ai
from analysis.models import ImageAnalysis
from .models import ChatMessage, Conversation

@login_required
def chat(request, pk=None):
    conv = get_object_or_404(Conversation, pk=pk, user=request.user) if pk else None
    return render(request, "chatbot/chat.html", {
        "conv": conv, "convs": Conversation.objects.filter(user=request.user)[:15],
        "chat_messages": conv.messages.all() if conv else [],
        "analyses": ImageAnalysis.objects.filter(user=request.user, result__isnull=False)[:10],
        "profile": get_profile(request.user), "analysis_id": request.GET.get("analysis", ""),
    })

@login_required
@require_POST
def send(request):
    try:
        data = json.loads(request.body or "{}")
    except json.JSONDecodeError:
        return JsonResponse({"error": "Bad request."}, status=400)
    text = str(data.get("message", "")).strip()[:1000]
    if not text:
        return JsonResponse({"error": "Please type or speak a question."}, status=400)
    conv = None
    if data.get("conversation_id"):
        conv = get_object_or_404(Conversation, pk=data["conversation_id"], user=request.user)
    analysis = None
    if data.get("analysis_id"):
        analysis = get_object_or_404(ImageAnalysis, pk=data["analysis_id"], user=request.user)
    history = list(conv.messages.order_by("-id")[:10])[::-1] if conv else []   # last 10 messages = context
    try:
        reply = ai.chat_reply(history, text, get_profile(request.user), analysis)
    except ai.AIError as e:
        return JsonResponse({"error": str(e)}, status=502)
    if not conv:
        conv = Conversation.objects.create(user=request.user, title=text[:70])
    ChatMessage.objects.create(conversation=conv, role="user", text=text)
    ChatMessage.objects.create(conversation=conv, role="ai", text=reply)
    return JsonResponse({"reply": reply, "conversation_id": conv.pk})

@login_required
@require_POST
def delete(request, pk):
    get_object_or_404(Conversation, pk=pk, user=request.user).delete()
    return redirect("chat")
