# ArduLab — prototipo Django

Prototipo educativo construido a partir de `Ing_Software_ArduLab_Evaluacion3.pdf`. Incluye catálogo de cursos por nivel, lecciones paso a paso, ejemplos de código, buscador de componentes, actividades con retroalimentación, registro e inicio de sesión y panel de progreso individual. La gestión de cursos, lecciones y actividades se realiza desde Django Admin.

## Requisitos

- Python 3.12–3.14
- Django 5.2.8 o superior de la serie 5.2

## Ejecutar en Windows PowerShell

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo
python manage.py runserver
```

Abre `http://127.0.0.1:8000/`. Para crear un administrador y editar el contenido:

```powershell
python manage.py createsuperuser
```

Después ingresa a `http://127.0.0.1:8000/admin/`. `seed_demo` se puede ejecutar más de una vez sin duplicar el contenido inicial.

## Verificación local

```powershell
python manage.py check
python manage.py test learning -v 1
```

La suite contiene 18 pruebas funcionales y 6 de seguridad. Los casos y resultados se documentan en [docs/MATRIZ_PRUEBAS.xlsx](docs/MATRIZ_PRUEBAS.xlsx) y la versión CSV para Excel [docs/MATRIZ_PRUEBAS.csv](docs/MATRIZ_PRUEBAS.csv); la reflexión y el análisis de correcciones están en [docs/EVALUACION.md](docs/EVALUACION.md).

## Configuración para un despliegue

El modo local usa SQLite y `DEBUG=True` para facilitar la demostración. Antes de publicar, configura `DJANGO_DEBUG=0`, `DJANGO_SECRET_KEY` con un secreto aleatorio, `DJANGO_ALLOWED_HOSTS` con los dominios reales, HTTPS y una base administrada con copias de seguridad. Este prototipo no implementa un proveedor cloud, respaldos automáticos, telemetría ni un SLA; la evaluación de rendimiento y continuidad requiere un despliegue separado.
