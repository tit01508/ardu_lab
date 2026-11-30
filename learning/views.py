from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from .models import Activity, ActivityAttempt, Component, Course

def home(request):
    courses = Course.objects.filter(published=True)[:3]
    return render(request, "learning/home.html", {"courses": courses, "components_count": Component.objects.count()})

def courses(request):
    items = Course.objects.filter(published=True)
    query = request.GET.get("q", "").strip()[:100]
    level = request.GET.get("nivel", "")
    if query:
        items = items.filter(Q(title__icontains=query) | Q(summary__icontains=query) | Q(description__icontains=query))
    if level in {"Inicial", "Intermedio", "Avanzado"}:
        items = items.filter(level=level)
    return render(request, "learning/courses.html", {"courses": items, "query": query, "level": level})

def course_detail(request, slug):
    course = get_object_or_404(Course.objects.filter(published=True).prefetch_related("lessons", "activities"), slug=slug)
    return render(request, "learning/course_detail.html", {"course": course})

def components(request):
    items = Component.objects.all()
    query = request.GET.get("q", "").strip()[:100]
    if query:
        items = items.filter(Q(name__icontains=query) | Q(category__icontains=query) | Q(description__icontains=query))
    return render(request, "learning/components.html", {"components": items, "query": query})

def activities(request):
    return render(request, "learning/activities.html", {"activities": Activity.objects.filter(course__published=True).select_related("course")})

@login_required
@require_POST
def submit_activity(request, activity_id):
    activity = get_object_or_404(Activity, pk=activity_id, course__published=True)
    raw_answer = request.POST.get("answer", "")
    try:
        answer = int(raw_answer)
    except (TypeError, ValueError):
        messages.error(request, "Selecciona una alternativa válida.")
        return redirect("activities")
    if answer < 0 or answer >= len(activity.options):
        messages.error(request, "La alternativa seleccionada no existe.")
        return redirect("activities")
    correct = answer == activity.correct_index
    ActivityAttempt.objects.create(user=request.user, activity=activity, answer_index=answer, is_correct=correct)
    messages.success(request, activity.explanation if correct else "Todavía no. " + activity.explanation)
    return redirect("activities")

@login_required
def dashboard(request):
    attempts = ActivityAttempt.objects.filter(user=request.user).select_related("activity", "activity__course")
    total = attempts.count()
    correct = attempts.filter(is_correct=True).count()
    return render(request, "learning/dashboard.html", {"attempts": attempts[:8], "total": total, "correct": correct, "rate": round(correct * 100 / total) if total else 0})

def register(request):
    form = UserCreationForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        return redirect("dashboard")
    return render(request, "learning/register.html", {"form": form})
