# Diseño — News X Forum

Tema **"biblioteca nocturna"**: púrpura elegante sobre fondos oscuros, luz cálida tenue, sin neón ni cyberpunk.
Toda la paleta y los estilos de componentes viven en `core/static/core/css/theme.css`.
La geometría del Bento Grid (columnas, spans, responsive) vive en `news/static/news/css/bento.css`.

## Paleta

| Variable | Hex | Uso |
|---|---|---|
| `--bg-canvas` (`--bg-base`) | `#14101F` | Fondo general de la página |
| `--bg-surface` | `#1C1729` | Tarjetas, celdas Bento, contenedores |
| `--bg-elevated` | `#241E33` | Elementos elevados y celda destacada del Bento |
| `--bg-footer` | `#100D19` | Recuadro del pie de página (más oscuro que el canvas) |
| `--bg-footer-deep` | `#0B0812` | Fondo del pie de página detrás del recuadro |
| `--border-subtle` | `#2E2740` | Bordes de 1px y separadores |
| `--accent-primary` (`--accent`) | `#7C5CBF` | Botones primarios, enlaces activos, badges, hover de celda |
| `--accent-hover` | `#8F70D0` | Hover de botones y enlaces |
| `--accent-muted` | `#4A3A6E` | Borde de comentarios, estados inactivos |
| `--text-primary` | `#EDE8F5` | Texto principal (lavanda, nunca blanco puro) |
| `--text-secondary` | `#A89EC0` | Texto secundario, metadatos, fechas |
| `--text-muted` | `#6E6485` | Texto terciario y placeholders |
| `--highlight` | `#E8C97A` | Dorado cálido: acento de distinción |
| `--success` | `#6FA88A` | Confirmaciones de pago, estados `paid` |
| `--danger` | `#C96B6B` | Errores y cancelaciones |

El fondo no es plano: `--bg-canvas` + dos gradientes radiales muy sutiles (esquina superior izquierda e inferior derecha) + patrón de puntos al 3% de opacidad, con `background-attachment: fixed`.

El scrim de las tarjetas Bento (`--scrim-gradient`) usa `linear-gradient(to top, rgba(10,8,18,0.92) 0%, rgba(10,8,18,0.45) 55%, transparent 100%)` para mantener contraste WCAG sobre fotos claras o gráficos saturados.

## Tipografía

- Titulares: **Fraunces** (serif, Google Fonts, `display=swap`), h1 `2.5rem`, h2 `1.75rem`, h3 `1.25rem`, interlineado `1.2`.
- Cuerpo: **Inter** (sans, Google Fonts, `display=swap`), `1rem`, interlineado `1.6`, `small` `0.875rem`.
- Máximo dos familias tipográficas.

## Regla del dorado (máximo 5% de superficie)

`#E8C97A` es el único color que rompe la armonía púrpura. **Solo** se usa en:

1. Badge **Premium** de noticias bloqueadas (`.badge-premium`).
2. Botón **"Desbloquear lectura completa"** y CTA de pago (`.btn-cta`).
3. Precio en la página de pago (`.price`) y número de orden en la confirmación.
4. Punto final decorativo del logo `News X Forum.` en la navbar (explícitamente solicitado; ocupa unos pocos píxeles).

En cualquier otro lugar: acento púrpura o neutros. Nunca dorado para títulos de sección, enlaces normales ni bordes.

## Cómo cambiar el acento en el futuro

Edita **solo `:root` en `core/static/core/css/theme.css`**:

- `--accent-primary` (alias `--accent`): color principal de botones, enlaces activos y badge de categoría activa.
- `--accent-hover`: variante más clara para hover.
- `--accent-muted`: variante apagada para bordes de comentarios y badges secundarios.
- Si cambias `--accent-primary`, actualiza también los `rgba(124, 92, 191, ...)` de los halo/focus y la categoría activa para mantener coherencia.

No hace falta tocar templates ni `bento.css`: todos los componentes consumen las variables CSS.

## Restricciones de estilo

Sin colores neón ni saturaciones > 80%; sin `#FFFFFF` ni `#000000` en texto/fondo; sin sombras con blur > 12px u opacidad > 0.4; transiciones ≤ 300ms limitadas a `transform` y `opacity`, y sin loops infinitos; `@media (prefers-reduced-motion: reduce)` desactiva transiciones y desplazamientos; diseño responsive (Bento a 1 columna y navbar colapsable bajo 768px).
