from django.contrib import messages
from django.contrib.auth import get_user_model, login, logout
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST
from analysis.models import ImageAnalysis
from .forms import ProfileForm, RegisterForm
from .models import LANGUAGES, Profile
from django.utils.http import url_has_allowed_host_and_scheme

User = get_user_model()

def get_profile(user):
    """Return the user's profile, creating it if missing (e.g. admin-created users)."""
    return Profile.objects.get_or_create(user=user)[0]

def landing(request):
    return render(request, "landing.html")

def register(request):
    form = RegisterForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        d = form.cleaned_data
        user = User.objects.create_user(d["contact"], email=d["contact"] if "@" in d["contact"] else "",
                                        password=d["password1"], first_name=d["name"])
        Profile.objects.create(user=user, country=d["country"], state=d["state"], district=d["district"],
                               village=d["village"], language=d["language"])
        login(request, user)
        messages.success(request, "Welcome to KrishiMitra AI!")
        return redirect("dashboard")
    return render(request, "accounts/register.html", {"form": form})

@login_required
def dashboard(request):
    return render(request, "dashboard.html", {
        "profile": get_profile(request.user),
        "recent": ImageAnalysis.objects.filter(user=request.user)[:5],
        "languages": LANGUAGES,
    })

@login_required
@require_POST
def set_language(request):
    code = request.POST.get("language")
    if code in dict(LANGUAGES):
        request.session["lang"] = code          # works for visitors who are not logged in
        if request.user.is_authenticated:
            p = get_profile(request.user)
            p.language = code
            p.save()
    nxt = request.POST.get("next", "")
    if not url_has_allowed_host_and_scheme(nxt, allowed_hosts={request.get_host()}):
        nxt = "/"
    return redirect(nxt)
@login_required
def profile(request):
    p = get_profile(request.user)
    form = ProfileForm(request.POST or None, instance=p, initial={"name": request.user.first_name})
    if request.method == "POST" and form.is_valid():
        form.save()
        request.user.first_name = form.cleaned_data["name"]
        request.user.save()
        messages.success(request, "Profile saved.")
        return redirect("profile")
    return render(request, "accounts/profile.html", {"form": form})

@login_required
@require_POST
def delete_account(request):
    """Deletes the user, profile, analyses, chats (cascade) and uploaded image files."""
    for img in __import__("analysis.models", fromlist=["AnalysisImage"]).AnalysisImage.objects.filter(analysis__user=request.user):
        img.file.delete(save=False)
    user = request.user
    logout(request)
    user.delete()
    messages.success(request, "Your account and all your data were deleted.")
    return redirect("landing")

def experts(request):
    return render(request, "experts.html")
