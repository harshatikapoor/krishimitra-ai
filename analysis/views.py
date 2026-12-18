import io
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.files.base import ContentFile
from django.http import FileResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from PIL import Image, ImageOps, UnidentifiedImageError
from accounts.views import get_profile
from . import ai
from .models import AnalysisImage, ImageAnalysis

MAX_FILES, MAX_MB = 3, 8

def clean_image(f):
    """Validate it is a real image, fix rotation, shrink to max 1280px, return JPEG bytes (saves AI cost + storage)."""
    if f.size > MAX_MB * 1024 * 1024:
        raise ValueError(f"'{f.name}' is bigger than {MAX_MB} MB.")
    try:
        Image.open(f).verify()
        f.seek(0)
        img = ImageOps.exif_transpose(Image.open(f)).convert("RGB")
    except (UnidentifiedImageError, OSError, Image.DecompressionBombError):
        raise ValueError(f"'{f.name}' is not a valid photo. Use JPG, PNG or WEBP.")
    img.thumbnail((1280, 1280))
    buf = io.BytesIO()
    img.save(buf, "JPEG", quality=80)
    return buf.getvalue()

def run_ai(analysis, profile):
    data = []
    for im in analysis.images.all():
        with im.file.open("rb") as fh:
            data.append(fh.read())
    try:
        analysis.result, analysis.error = ai.analyze_images(data, analysis, profile), ""
    except ai.AIError as e:
        analysis.result, analysis.error = None, str(e)
    analysis.save()

@login_required
def analyze(request):
    profile = get_profile(request.user)
    if request.method == "POST":
        files = request.FILES.getlist("photos")
        cat = request.POST.get("category")
        try:
            if cat not in dict(ImageAnalysis.CATEGORIES):
                raise ValueError("Please choose what you are analysing.")
            if not 1 <= len(files) <= MAX_FILES:
                raise ValueError(f"Please upload 1 to {MAX_FILES} photos.")
            cleaned = [clean_image(f) for f in files]
        except ValueError as e:
            messages.error(request, str(e))
            return render(request, "analysis/analyze.html", {"categories": ImageAnalysis.CATEGORIES, "post": request.POST})
        a = ImageAnalysis.objects.create(
            user=request.user, category=cat, crop_type=request.POST.get("crop_type", "")[:60],
            crop_age=request.POST.get("crop_age", "")[:40], description=request.POST.get("description", "")[:600],
            language=profile.language)
        for i, b in enumerate(cleaned):
            AnalysisImage.objects.create(analysis=a, file=ContentFile(b, name=f"{a.pk}_{i}.jpg"))
        run_ai(a, profile)
        return redirect("analysis_result", pk=a.pk)
    return render(request, "analysis/analyze.html", {"categories": ImageAnalysis.CATEGORIES,
                                                     "post": {"category": request.GET.get("category", "")}})

SECTIONS = [("What the AI can see", "visible_observations"), ("Possible causes", "possible_causes"),
            ("Evidence and limits", "evidence_and_limitations"), ("Do this now", "immediate_actions"),
            ("Next few days", "short_term_solutions"), ("Water management", "water_management"),
            ("Prevention", "long_term_prevention"), ("When to ask an expert", "when_to_get_expert_help"),
            ("Precautions", "precautions"), ("Questions to help the AI", "follow_up_questions")]

@login_required
def result(request, pk):
    a = get_object_or_404(ImageAnalysis, pk=pk, user=request.user)
    sections = [(t, a.result[k]) for t, k in SECTIONS if a.result and a.result.get(k)]
    return render(request, "analysis/result.html", {"a": a, "sections": sections})

@login_required
@require_POST
def retry(request, pk):
    a = get_object_or_404(ImageAnalysis, pk=pk, user=request.user)
    if a.error:   # only retry failed analyses, so the same photo is never sent twice for no reason
        run_ai(a, get_profile(request.user))
    return redirect("analysis_result", pk=a.pk)

@login_required
def image(request, pk):
    """Private image delivery: only the owner can open it."""
    im = get_object_or_404(AnalysisImage, pk=pk, analysis__user=request.user)
    return FileResponse(im.file.open("rb"), content_type="image/jpeg")

@login_required
def history(request):
    qs = ImageAnalysis.objects.filter(user=request.user).prefetch_related("images")
    crop = request.GET.get("crop", "").strip()
    if crop:
        qs = qs.filter(crop_type__icontains=crop).order_by("created")   # oldest first = growth timeline
    return render(request, "analysis/history.html", {"items": qs, "crop": crop})

@login_required
@require_POST
def delete(request, pk):
    a = get_object_or_404(ImageAnalysis, pk=pk, user=request.user)
    for im in a.images.all():
        im.file.delete(save=False)
    a.delete()
    messages.success(request, "Analysis deleted.")
    return redirect("history")
