# ArduLab — reflexión de tendencias, seguridad y pruebas

## 1. Alcance del prototipo

ArduLab es una plataforma web de apoyo al aprendizaje de Arduino. El informe base define una página informativa, catálogo educativo, clasificación por nivel, explicaciones de componentes, ejemplos de programación, ejercicios prácticos, retroalimentación, tutoriales paso a paso, búsqueda, repetición de actividades, orden recomendado e inicio de sesión y gestión por administrador. El prototipo materializa esos flujos en Django. El simulador electrónico fue rechazado explícitamente en el alcance del documento, por lo que esta versión no ejecuta sketches ni simula circuitos.

Los cursos, lecciones, actividades y componentes se guardan como entidades Django y se editan desde Django Admin. Los ejemplos de Arduino se presentan como texto. Las actividades registran intentos asociados a la cuenta que los envió. La base SQLite local permite ejecutar la demostración sin servicios externos.

## 2. Tendencias tecnológicas: SaaS, IaaS y Cloud Computing (3.1.1)

- **SaaS:** ArduLab puede evolucionar a un servicio educativo accesible desde navegador. Docentes y estudiantes entrarían a cursos y resultados sin instalar un programa local. El prototipo ya organiza el contenido como plataforma web, pero aún es de demostración y no incluye operación multiinstitucional, pagos, soporte ni SLA.
- **IaaS:** una publicación real podría usar máquinas virtuales o contenedores en infraestructura cloud para ejecutar Django, con base de datos administrada, almacenamiento de respaldos, balanceo y monitoreo. Esto da control de sistema operativo y escalado, pero el equipo debe configurar parches, firewall, TLS, secretos, copias y recuperación.
- **Cloud Computing:** permite ampliar recursos según demanda, separar aplicación y base de datos, centralizar respaldos y acceder desde dispositivos distintos. A cambio, introduce dependencia del proveedor, costos variables, disponibilidad de red y decisiones sobre ubicación y acceso a datos. Para una versión educativa, se debe minimizar la información personal, definir retención, cifrado, control de roles, portabilidad de respaldos y plan de salida del proveedor.

En la entrega actual SQLite y el servidor de desarrollo son locales; por tanto, cloud se presenta como decisión de evolución y no como una capacidad ya implementada. El uso de almacenamiento local simplifica el prototipo, pero no ofrece alta disponibilidad, réplica ni recuperación automatizada.

## 3. Confiabilidad y protección de datos (3.1.2)

La solución limita la información personal a nombre de usuario y contraseña gestionados por el sistema de autenticación de Django. Las contraseñas se guardan mediante el hasher de Django, no como texto plano. El panel de progreso requiere autenticación y consulta únicamente intentos del usuario conectado. Cursos no publicados y rutas inexistentes devuelven 404. Las respuestas se validan en el servidor, las mutaciones requieren POST y los formularios incluyen CSRF. Django escapa por defecto el contenido de plantillas.

Las cookies de sesión y CSRF se configuran como HttpOnly y SameSite=Lax, y se habilita protección contra MIME sniffing y framing. En modo de despliegue (`DJANGO_DEBUG=0`) se exige HTTPS y cookies seguras. La base de datos local no cifra por sí sola el archivo: producción requiere un servicio administrado o cifrado de volumen, control de acceso, respaldos cifrados, restauraciones probadas y política de retención. No se recopilan correos, ubicación ni datos de menores en este prototipo; una puesta en marcha escolar necesitaría revisar consentimiento, privacidad y tratamiento de datos aplicable.

La disponibilidad, tolerancia a fallos, restauración y carga máxima no se midieron. La meta de respuesta de 3 segundos que aparece en el PDF es un requisito pendiente de medición con infraestructura y condiciones de red representativas.

## 4. Ley 21.459

La Ley 21.459 chilena tipifica, entre otras conductas, el ataque a la integridad de sistemas, el acceso ilícito, la interceptación ilícita, el ataque a la integridad de datos, la falsificación informática, la receptación de datos y el fraude informático. En ArduLab esto se traduce en proteger cuentas y rutas administrativas, impedir cambios de estado sin autorización, validar datos entrantes y conservar separación de datos por usuario. Las pruebas de acceso al panel, rutas de actividad inválidas, CSRF y aislamiento del progreso son controles técnicos relacionados con ese objetivo.

La ley penal no se satisface solo con controles de software: hacen falta administración de cuentas, gestión de incidentes y evidencia, capacitación, procedimientos de respaldo y revisión jurídica en el contexto de uso. La referencia consultada es la versión de LeyChile indicada por la Biblioteca del Congreso Nacional, actualizada al 1 de abril de 2025.

## 5. Buenas prácticas OWASP

Se usa OWASP Top 10:2025 como referencia de concienciación, que enumera control de acceso roto, configuración insegura, fallas de cadena de suministro, fallas criptográficas, inyección, diseño inseguro, fallas de autenticación, integridad de software o datos, fallas de logging/alertas y manejo incorrecto de excepciones. Aplicaciones concretas en este prototipo:

- **A01 / control de acceso:** `login_required`, administración protegida y datos de progreso filtrados por `request.user`.
- **A02 / configuración:** secretos y hosts por variables de entorno, cookies seguras y redirección HTTPS al salir de DEBUG.
- **A04 / criptografía:** hash de contraseñas con el framework y TLS requerido en producción; la base SQLite local no cifra datos en reposo.
- **A05 / inyección:** ORM y parámetros enlazados; no se construye SQL desde la búsqueda.
- **A07 / autenticación:** validadores de contraseña del framework y sesión administrada por Django.
- **A08 / integridad:** cambios de actividad por POST con CSRF, validación de alternativas y relaciones con claves foráneas.
- **A10 / excepciones:** identificadores y valores de respuesta no válidos se rechazan mediante 404 o mensajes controlados.

La prueba automatizada no reemplaza una revisión profesional, un escaneo de dependencias ni una prueba de penetración. La dependencia debe instalarse desde un paquete oficial y mantenerse actualizada.

## 6. Reflexión ética IEEE-CS/ACM

El Código de Ética y Práctica Profesional de Ingeniería de Software conjunto IEEE-CS/ACM orienta a actuar en el interés público, producir software de calidad, emitir juicios íntegros y comunicar con honestidad. Para ArduLab, esto significa no presentar el prototipo como simulador funcional ni afirmar disponibilidad o seguridad que no se han probado; proteger el progreso del estudiante; ofrecer explicaciones que ayuden a corregir errores sin avergonzar; y escribir ejemplos seguros para circuitos físicos. La plataforma debe promover aprendizaje accesible, reconocer límites de los contenidos y corregir fallos cuando las pruebas los revelen.

## 7. Plan y ejecución de pruebas (3.1.5)

Se ejecutaron 24 casos automatizados con Django TestCase: 18 funcionales y 6 de seguridad. Cada prueba genera entradas controladas en una base de datos temporal, ejecuta una petición HTTP y compara el resultado con la salida esperada. Los resultados individuales aparecen en la matriz CSV.

| Grupo | Casos | Resultado |
|---|---:|---|
| Funcionales | 18 | 18 aprobados |
| Seguridad | 6 | 6 aprobados |
| Total | 24 | 24 aprobados |

### Fallos encontrados y correcciones

En la primera ejecución del conjunto de pruebas, la aplicación respondía correctamente al abrir la portada fuera del test runner, pero el runner lanzaba una excepción al copiar el contexto de plantilla: el entorno disponible tenía Django 4.2.30 con Python 3.14, combinación anterior al soporte oficial de esa versión de Python. Se cambió el mínimo de dependencia a Django 5.2.8, que incorpora compatibilidad con Python 3.14; además, se añadió una adaptación limitada a la suite de prueba para que el entorno local pueda ejecutar ahora los casos mientras siga instalado Django 4.2. Con esta adaptación, el chequeo del proyecto no reporta problemas y los 24 casos pasan. La adaptación no cambia las vistas ni la lógica de la aplicación.

Durante la revisión de contenido se detectó también que las alternativas iniciales de demostración no coincidían con la explicación de algunas lecciones. Se corrigieron las preguntas, alternativas y respuestas esperadas del comando `seed_demo`; volver a ejecutar el comando actualiza esas actividades sin duplicarlas.

Las correcciones apoyan principios de la familia ISO/IEC 27000: gestión de riesgos y mejora continua (ISO/IEC 27001), aplicación de controles de acceso, autenticación, configuración, protección de datos y operación segura (ISO/IEC 27002). Es una alineación de diseño para el prototipo, no una certificación ni una auditoría de conformidad. La matriz vincula cada prueba con su problema o control y registra el resultado observado.

## 8. Límites y mejoras siguientes

1. Desplegar en entorno de prueba con PostgreSQL, TLS, gestión externa de secretos y configuración de `DEBUG=False`.
2. Definir respaldo, restauración, disponibilidad objetivo, registro de eventos administrativos y procedimiento de respuesta a incidentes.
3. Medir carga y tiempos con red/dispositivos reales; aplicar optimizaciones solo después de medir.
4. Revisar accesibilidad con teclado, contraste y lectores de pantalla con participantes.
5. Evaluar riesgos de privacidad y consentimiento para el contexto escolar antes de incorporar datos de estudiantes.
6. Mantener dependencias y validar sus vulnerabilidades en cada ciclo de publicación.

## Referencias

- Biblioteca del Congreso Nacional de Chile, [Ley 21.459 en LeyChile](https://www.bcn.cl/leychile/Navegar?idNorma=1177743&idParte=10343826&idVersion=2025-04-01).
- OWASP Foundation, [OWASP Top 10:2025](https://top10.owasp.org/2025/0x00_2025-Introduction/).
- IEEE Computer Society / ACM, [Code of Ethics for Software Engineers](https://www.computer.org/education/code-of-ethics).
- Django Project, [compatibilidad de Python y Django](https://docs.djangoproject.com/en/6.0/faq/install/).
- Proyecto de referencia: `Ing_Software_ArduLab_Evaluacion3.pdf`, secciones 12–15.
