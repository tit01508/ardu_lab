from django.contrib.auth import views as auth_views
from django.urls import path
from . import views

urlpatterns = [
    path("", views.home, name="home"), path("cursos/", views.courses, name="courses"),
    path("cursos/<slug:slug>/", views.course_detail, name="course_detail"),
    path("componentes/", views.components, name="components"),
    path("actividades/", views.activities, name="activities"),
    path("actividades/<int:activity_id>/responder/", views.submit_activity, name="submit_activity"),
    path("progreso/", views.dashboard, name="dashboard"),
    path("registro/", views.register, name="register"),
    path("ingresar/", auth_views.LoginView.as_view(template_name="learning/login.html"), name="login"),
    path("salir/", auth_views.LogoutView.as_view(), name="logout"),
]
