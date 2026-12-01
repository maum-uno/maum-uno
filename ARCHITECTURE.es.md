# Arquitectura del sistema: gobernanza sobria para trabajar con IA

> [Read in English](./ARCHITECTURE.md)

Este documento explica, sin adornos ni humo técnico, cómo una persona que no viene de ingeniería de software sostiene múltiples proyectos web, editoriales y de comercio ético desde una PC local y un único VPS Linux, usando agentes de IA sin que alucinen ni rompan producción.

---

## 1. El punto de partida

Cuando alguien que no es programador empieza a construir con agentes de IA, el cuello de botella casi nunca es generar código: es **evitar la deriva**:
* Los agentes inventan métricas, causas o detalles para sonar convincentes.
* A veces truncan roadmaps o borran contexto al reescribir archivos largos.
* La documentación se duplica entre carpetas hasta contradecirse.
* Sitios simples terminan dependiendo de decenas de herramientas SaaS pagas.

Mi base viene de más de 14 años en traducción técnica y control de calidad bajo pautas ISO 9001, sumado a operación real. En vez de copiar estructuras pensadas para equipos grandes de ingeniería, armé un sistema acotado sobre cinco pilares.

---

## 2. Los cinco pilares

```mermaid
flowchart LR
    L0["Layer Zero (Seguridad y honestidad)"] --> Root["AGENTS.md raíz (Matriz SSOT)"]
    Root --> Std["standards/ (Manuales IF -> THEN)"]
    Root --> Tools["tools/ (Scripts stdlib y QA)"]
    Work["PC local"] <-->|"Tailscale + Syncthing (.stignore)"| VPS["VPS Linux"]
    TG["Telegram HITL (Lista blanca + os.killpg)"] --> VPS
    Tools --> Guard["task_guard.py (Guardia del 30%)"]
```

### Pilar 1: gobernanza por capas y fuente única de verdad (SSOT)
En lugar de meter un archivo gigante de instrucciones en cada carpeta, las reglas se separan por nivel de responsabilidad:

1. **Layer Zero (invariantes globales):** Reglas inmutables transversales: honestidad operativa, bloqueo de solo lectura en preguntas de verificación, consentimiento previo antes de acciones destructivas y confinamiento por carpeta de proyecto. Ver [`governance/AGENTS.layer0.example.md`](./governance/AGENTS.layer0.example.md).
2. **Orquestador raíz (`AGENTS.md` + matriz SSOT):** Asigna un único dueño para cada tipo de verdad (catálogo de proyectos vs. infraestructura vs. manuales técnicos vs. documentación local). Ver [`governance/AGENTS.root.example.md`](./governance/AGENTS.root.example.md).
3. **Manuales técnicos canónicos (`standards/`):** Reglas de producción escritas como disparadores binarios `SI -> ENTONCES` nacidos de fallos reales (inversión de colores en modo oscuro en emails, encuadre en monitores 4K, cabeceras `noindex` en staging). El agente debe leer el manual correspondiente *antes* de tocar código.

### Pilar 2: honestidad operativa y frenos de seguridad
Tres reglas concretas eliminan la mayoría de los errores de los agentes:
* **Las preguntas de verificación son estrictamente de solo lectura:** Preguntar *"¿X tiene Y?"* o *"¿corriste Z?"* bloquea ediciones en ese turno hasta informar la realidad exacta.
* **Disyuntor ante refutación:** Si una prueba refuta una hipótesis, el agente frena e informa en lugar de encadenar parches por ensayo y error.
* **Respaldo en fuentes primarias:** Las afirmaciones sobre salud, ciencia o políticas deben apoyarse en registros primarios o literatura revisada por pares (con apoyo de [`tools/pubmed_search.py`](./tools/pubmed_search.py)).

### Pilar 3: protección física del roadmap (`task_guard.py`)
Al editar archivos largos de tareas (`task.md`), un agente puede recortar secciones por error. Cada proyecto mantiene un espejo `task_backup.md` y aplica una **guardia del 30%**:
* Antes y después de ejecuciones automatizadas se comparan líneas, bytes y hash SHA-256 contra `task_backup.md`.
* Si una modificación reduce el archivo más de un 30%, se bloquea la sobrescritura del backup para rescate inmediato.
* Implementación independiente: [`tools/task_guard.py`](./tools/task_guard.py).

### Pilar 4: infraestructura austera (PC local + VPS)
Sin orquestadores cloud complejos, todo el entorno corre sobre:
* **Una PC Windows + un VPS Linux** conectados por red privada cifrada (**Tailscale**).
* **Espejo bidireccional en tiempo real con Syncthing**, delimitado por un `.stignore` maestro (ver [`governance/stignore.example`](./governance/stignore.example)) para que archivos pesados, caches, `.git/` y `.venv/` no saturen disco ni ancho de banda.
* **Secretos centralizados fuera del código** (`.env`).
* **Puente remoto por Telegram con control humano (patrón):** Las tareas en servidor se operan mediante lista blanca estricta de `chat_id`, serialización por chat con `asyncio.Lock` (dejando `/cancel` libre de bloqueo), aislamiento de grupos de procesos (`start_new_session=True` + `os.killpg` para no dejar procesos huérfanos) y redacción automática de tokens en logs.

### Pilar 5: herramientas sin bloat y criterio ético
Las utilidades usan la librería estándar de Python siempre que sea posible (o una única dependencia puntual como `Pillow` o `playwright`):
* [`tools/web_inspect.py`](./tools/web_inspect.py) — Verificación con Playwright de estado HTTP, errores de consola JS, recursos rotos, selectores y capturas móvil/escritorio.
* [`tools/image_compositor.py`](./tools/image_compositor.py) — Limpieza de halos blancos en canal alpha (*defringing*), badges con supersampling 4x y sombras de contacto con `Pillow`.
* [`tools/pubmed_search.py`](./tools/pubmed_search.py) — Cliente sin dependencias externas para consultar metadatos y abstracts en PubMed.
* [`tools/task_guard.py`](./tools/task_guard.py) — Guardián de integridad del 30% y SHA-256 para archivos `task.md`.

**Qué queda afuera a propósito:** Proxies, scrapers, puentes de control de hosting y auditores masivos de flota no se publican para evitar regalar herramientas de doble uso.

---

## 3. Solicitud de manuales y herramientas extendidas

Los manuales operativos avanzados (arquitectura WooCommerce de alto rendimiento y HPOS, feeds dinámicos para Google Shopping y Meta, infraestructura de email y DNS, SDLC en 3 entornos, geometría de tarjetas Open Graph) y utilidades extendidas viven en un **repositorio privado (`maum-uno-extended`)**.

Comparto acceso de lectura de forma selectiva **solo con proyectos que busquen un impacto positivo real** (construcción ecológica, comercio ético, bienestar animal, educación abierta o salud no explotativa). Si estás construyendo algo en esa línea, podés escribirme por [LinkedIn](https://www.linkedin.com/in/mauromiceli) contándome brevemente en qué estás trabajando.
