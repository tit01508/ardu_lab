from django.conf import settings
from django.db import models

class Course(models.Model):
    LEVELS = [("Inicial", "Inicial"), ("Intermedio", "Intermedio"), ("Avanzado", "Avanzado")]
    title = models.CharField(max_length=120)
    slug = models.SlugField(unique=True)
    summary = models.CharField(max_length=240)
    description = models.TextField()
    level = models.CharField(max_length=20, choices=LEVELS, default="Inicial")
    duration = models.CharField(max_length=40, default="30 min")
    icon = models.CharField(max_length=8, default="⚡")
    order = models.PositiveSmallIntegerField(default=0)
    published = models.BooleanField(default=True)
    class Meta:
        ordering = ["order", "title"]
    def __str__(self):
        return self.title

class Lesson(models.Model):
    course = models.ForeignKey(Course, related_name="lessons", on_delete=models.CASCADE)
    title = models.CharField(max_length=120)
    body = models.TextField()
    code = models.TextField(blank=True)
    order = models.PositiveSmallIntegerField(default=0)
    class Meta:
        ordering = ["order"]
    def __str__(self):
        return f"{self.course}: {self.title}"

class Component(models.Model):
    name = models.CharField(max_length=100)
    category = models.CharField(max_length=60)
    description = models.TextField()
    use_case = models.CharField(max_length=180)
    icon = models.CharField(max_length=8, default="◉")
    class Meta:
        ordering = ["category", "name"]
    def __str__(self):
        return self.name

class Activity(models.Model):
    course = models.ForeignKey(Course, related_name="activities", on_delete=models.CASCADE)
    title = models.CharField(max_length=120)
    prompt = models.TextField()
    options = models.JSONField(default=list)
    correct_index = models.PositiveSmallIntegerField(default=0)
    explanation = models.TextField()
    order = models.PositiveSmallIntegerField(default=0)
    class Meta:
        ordering = ["order"]
    def __str__(self):
        return self.title

class ActivityAttempt(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, related_name="activity_attempts", on_delete=models.CASCADE)
    activity = models.ForeignKey(Activity, related_name="attempts", on_delete=models.CASCADE)
    answer_index = models.PositiveSmallIntegerField()
    is_correct = models.BooleanField()
    created_at = models.DateTimeField(auto_now_add=True)
    class Meta:
        ordering = ["-created_at"]
