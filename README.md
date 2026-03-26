# Agente de User Stories - Tipti

Agente de Claude Code para ayudar a Product Owners a estructurar historias de usuario con contexto funcional, tecnico y de UI/UX, integrado con Jira, Confluence y Figma via MCP.

## Estructura del Proyecto

```
DMN/
├── CLAUDE.md                              # Instrucciones del agente (contexto Tipti, dominios, stack)
├── .claude/
│   ├── settings.json                      # Configuracion de MCP servers (Jira, Confluence, Figma)
│   └── commands/                          # Slash commands disponibles
│       ├── create-user-story.md           # /create-user-story - Crea una historia completa
│       ├── story-mapping.md               # /story-mapping - Genera User Story Mapping
│       ├── review-design.md               # /review-design - Revisa disenos de Figma
│       ├── analyze-epic.md                # /analyze-epic - Descompone epica en historias
│       └── sync-jira.md                   # /sync-jira - Sincroniza historias con Jira
└── templates/
    ├── user-story.md                      # Plantilla estandar de historia de usuario
    └── story-mapping.md                   # Plantilla de User Story Mapping
```

## Configuracion

### 1. Variables de Entorno

Configura las siguientes variables de entorno para las integraciones MCP:

```bash
# Atlassian (Jira + Confluence)
export ATLASSIAN_SITE_URL="https://tu-workspace.atlassian.net"
export ATLASSIAN_USER_EMAIL="tu-email@tipti.com"
export ATLASSIAN_API_TOKEN="tu-api-token"

# Figma
export FIGMA_PERSONAL_ACCESS_TOKEN="tu-figma-token"
export FIGMA_TEAM_ID="tu-team-id"
```

### 2. Obtener Tokens

**Atlassian API Token:**
1. Ve a https://id.atlassian.com/manage-profile/security/api-tokens
2. Crea un nuevo API token
3. Copia el token generado

**Figma Personal Access Token:**
1. Ve a Figma > Settings > Account > Personal Access Tokens
2. Genera un nuevo token con permisos de lectura

### 3. Usar el Agente

Abre Claude Code en este directorio y usa los comandos:

```bash
# Crear una historia de usuario
/create-user-story Necesito que el cliente pueda programar entregas recurrentes semanales

# Generar un story mapping
/story-mapping Flujo de checkout con multiples metodos de pago

# Revisar disenos de Figma
/review-design https://figma.com/file/xxx/pantalla-checkout

# Analizar y descomponer una epica
/analyze-epic TIPTI-1234

# Sincronizar historias con Jira
/sync-jira Epica TIPTI-1234, crear todas las historias definidas
```

## Comandos Disponibles

| Comando | Descripcion |
|---------|-------------|
| `/create-user-story` | Crea una historia de usuario completa con criterios de aceptacion, consideraciones tecnicas y lineamientos UI/UX |
| `/story-mapping` | Genera un User Story Mapping completo con backbone, releases y dependencias |
| `/review-design` | Revisa disenos de Figma y genera especificaciones de UI/UX para desarrollo |
| `/analyze-epic` | Descompone una epica en historias de usuario priorizadas e independientes |
| `/sync-jira` | Sincroniza historias estructuradas creando tickets en Jira y documentando en Confluence |

## Flujo de Trabajo

```
PO describe requerimiento
        |
        v
  [Descubrimiento]
  - Buscar en Confluence docs existentes
  - Revisar disenos en Figma
  - Verificar backlog en Jira
        |
        v
  [Estructuracion]
  - Definir epica
  - Descomponer en historias (INVEST)
  - Criterios de aceptacion (Gherkin)
        |
        v
  [Enriquecimiento]
  - Consideraciones tecnicas por dominio
  - Lineamientos UI/UX desde Figma
  - Edge cases y flujos alternativos
  - Estimacion (story points)
        |
        v
  [Creacion]
  - Tickets en Jira via MCP
  - Story Mapping en Confluence via MCP
  - Links a Figma
```
