from django.contrib import admin
from .models import Activity, ActivityAttempt, Component, Course, Lesson

class LessonInline(admin.TabularInline):
    model = Lesson
    extra = 1

class ActivityInline(admin.TabularInline):
    model = Activity
    extra = 1

@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ("title", "level", "published", "order")
    list_filter = ("level", "published")
    prepopulated_fields = {"slug": ("title",)}
    inlines = [LessonInline, ActivityInline]

@admin.register(Component)
class ComponentAdmin(admin.ModelAdmin):
    list_display = ("name", "category")
    search_fields = ("name", "category", "description")

admin.site.register(ActivityAttempt)
