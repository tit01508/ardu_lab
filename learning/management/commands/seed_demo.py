from django.core.management.base import BaseCommand
from learning.models import Activity, Component, Course, Lesson

class Command(BaseCommand):
    help = "Carga datos de demostración de ArduLab de forma idempotente."
    def handle(self, *args, **options):
        data = [
            ("Primeros pasos con Arduino", "arduino-inicial", "Enciende tu curiosidad y conoce tu placa.", "Aprende qué es Arduino, cómo se conecta y cómo cargar tu primer programa.", "Inicial", "25 min", "⚡", [
                ("Conoce la placa", "Arduino es una plataforma de prototipado que combina una placa física y un entorno de programación. Sus pines permiten leer sensores y controlar componentes.", "", 1),
                ("Tu primer sketch", "Todo sketch de Arduino incluye setup(), que se ejecuta al iniciar, y loop(), que se repite mientras la placa está encendida.", "void setup() {\n  pinMode(LED_BUILTIN, OUTPUT);\n}\n\nvoid loop() {\n  digitalWrite(LED_BUILTIN, HIGH);\n  delay(1000);\n  digitalWrite(LED_BUILTIN, LOW);\n  delay(1000);\n}", 2),
            ]),
            ("Entradas y sensores", "sensores-arduino", "Convierte señales del entorno en datos útiles.", "Explora entradas analógicas y digitales, sensores y lectura de datos.", "Intermedio", "35 min", "◉", [
                ("Leer un sensor", "Las entradas digitales leen HIGH o LOW. Las entradas analógicas en placas compatibles convierten un voltaje en un valor numérico.", "int valor = analogRead(A0);\nSerial.println(valor);", 1),
            ]),
            ("Control de salidas", "salidas-arduino", "Activa luces, zumbadores y pequeños actuadores.", "Usa salidas digitales y PWM para controlar componentes de forma segura.", "Intermedio", "30 min", "⌁", [
                ("Controla un LED", "Una resistencia en serie limita la corriente que atraviesa el LED y protege el componente y la placa.", "const int led = 9;\nvoid setup(){ pinMode(led, OUTPUT); }\nvoid loop(){ analogWrite(led, 128); }", 1),
            ]),
        ]
        for order, (title, slug, summary, description, level, duration, icon, lessons) in enumerate(data, 1):
            course, _ = Course.objects.update_or_create(slug=slug, defaults={"title": title, "summary": summary, "description": description, "level": level, "duration": duration, "icon": icon, "order": order, "published": True})
            for lesson_order, (lesson_title, body, code, answer) in enumerate(lessons, 1):
                lesson, _ = Lesson.objects.update_or_create(course=course, order=lesson_order, defaults={"title": lesson_title, "body": body, "code": code})
                if slug == "arduino-inicial" and lesson_title == "Conoce la placa":
                    prompt, options, correct, explanation = "¿Qué función se ejecuta una vez al iniciar la placa?", ["setup()", "loop()", "analogRead()"], 0, "setup() se ejecuta una vez al iniciar el programa."
                elif slug == "arduino-inicial":
                    prompt, options, correct, explanation = "¿Qué ocurre con loop() mientras la placa está encendida?", ["Se ejecuta una vez", "Se repite continuamente", "Solo configura los pines"], 1, "loop() se repite continuamente mientras la placa está encendida."
                elif slug == "sensores-arduino":
                    prompt, options, correct, explanation = "¿Qué función permite leer una entrada analógica?", ["analogRead()", "digitalWrite()", "delay()"], 0, "analogRead() lee el valor de una entrada analógica."
                else:
                    prompt, options, correct, explanation = "¿Qué componente ayuda a limitar la corriente de un LED?", ["Un cable jumper", "Una resistencia en serie", "El puerto USB"], 1, "Una resistencia en serie limita la corriente y protege el LED."
                Activity.objects.update_or_create(course=course, order=lesson_order, defaults={"title": f"Comprueba: {lesson_title}", "prompt": prompt, "options": options, "correct_index": correct, "explanation": explanation})
        components = [
            ("Arduino Uno", "Placas", "Placa de desarrollo basada en ATmega328P, ideal para comenzar con entradas y salidas.", "Controlar un LED y leer sensores", "▤"),
            ("LED", "Salidas", "Diodo que emite luz cuando circula corriente en el sentido correcto.", "Indicadores visuales", "✦"),
            ("Resistencia 220 Ω", "Pasivos", "Limita la corriente en un circuito y ayuda a proteger componentes sensibles.", "Conectar en serie con un LED", "≋"),
            ("Protoboard", "Prototipado", "Base reutilizable para montar circuitos sin soldadura.", "Probar conexiones temporales", "▦"),
            ("Sensor de temperatura", "Sensores", "Componente que entrega una señal relacionada con la temperatura del entorno.", "Medir cambios de temperatura", "◉"),
            ("Cable jumper", "Conexiones", "Cable de conexión para protoboard y pines de la placa.", "Conectar alimentación y señales", "⌁"),
        ]
        for name, category, description, use_case, icon in components:
            Component.objects.update_or_create(name=name, defaults={"category": category, "description": description, "use_case": use_case, "icon": icon})
        self.stdout.write(self.style.SUCCESS("Datos de demostración cargados."))
