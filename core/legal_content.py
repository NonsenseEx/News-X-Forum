"""Contenido base de las páginas legales y normativas.

Texto de plantilla editable: no constituye asesoría legal.
"""

LEGAL_PAGES = {
    "terminos": {
        "title": "Términos de uso",
        "intro": "Condiciones generales para navegar y participar en News X Forum.",
        "sections": [
            (
                "Naturaleza del proyecto",
                "News X Forum es un proyecto de demostración que agrega titulares públicos "
                "provenientes de fuentes externas y ofrece un espacio de discusión. El acceso "
                "premium se activa mediante un pago simulado local, sin cobros reales.",
            ),
            (
                "Contenido de terceros",
                "Los titulares, extractos, imágenes y marcas mostrados pertenecen a sus medios "
                "originales. Este sitio no reproduce el contenido íntegro de las noticias y "
                "enlaza a la fuente cuando está disponible.",
            ),
            (
                "Uso de cuentas",
                "Cada usuario es responsable de lo que publica en comentarios y en el foro. "
                "No se permite suplantación, acoso, spam ni publicación de material ilícito.",
            ),
        ],
    },
    "privacidad": {
        "title": "Privacidad",
        "intro": "Qué datos guarda este sitio y con qué finalidad.",
        "sections": [
            (
                "Datos de cuenta",
                "Se almacenan únicamente el nombre de usuario, el correo electrónico opcional "
                "y la contraseña cifrada necesarios para iniciar sesión.",
            ),
            (
                "Actividad en el sitio",
                "Se registran comentarios, posts, respuestas, reacciones y órdenes del pago "
                "simulado para mostrar el historial de la cuenta. No se procesan pagos reales "
                "ni se almacenan datos de tarjetas.",
            ),
            (
                "Servicios externos",
                "Las noticias se obtienen a través de GNews y las fuentes tipográficas y de "
                "estilos se cargan desde proveedores de CDN. Al abrir un enlace a un medio "
                "original se aplica la política de privacidad de ese sitio.",
            ),
        ],
    },
    "normas": {
        "title": "Normas de comunidad",
        "intro": "Lineamientos para mantener una conversación respetuosa.",
        "sections": [
            (
                "Debate con respeto",
                "Critica ideas, no personas. Se prohíben insultos, discriminación, amenazas "
                "y ataques personales en noticias y en el foro.",
            ),
            (
                "Calidad y contexto",
                "Comparte fuentes cuando sea posible, evita titulares engañosos y no publiques "
                "información falsa o deliberadamente descontextualizada.",
            ),
            (
                "Participación premium",
                "La lectura de noticias es pública. Comentar, responder en el foro y usar la "
                "reacción de corazón morado requieren acceso premium en modo demostración.",
            ),
        ],
    },
}
