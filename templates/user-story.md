# Template: Historia de Usuario

## Formato Estandar

```
[EPIC-ID] Epica: <Nombre de la Epica>
```

---

### Historia de Usuario

**ID:** [AUTO-GENERADO EN JIRA]
**Titulo:** Como [rol], quiero [accion], para [beneficio]
**Epica:** [Link a la epica]
**Prioridad:** [Critica | Alta | Media | Baja]
**Story Points:** [1 | 2 | 3 | 5 | 8 | 13]
**Sprint:** [Backlog | Sprint actual]

---

### Descripcion

#### Contexto Funcional
> Descripcion del contexto de negocio y por que esta historia es necesaria.
> Incluir referencias a flujos existentes en Confluence.

#### Flujo Principal
1. El usuario [accion 1]
2. El sistema [respuesta 1]
3. El usuario [accion 2]
4. El sistema [respuesta 2]

#### Flujos Alternativos
- **FA1:** [Descripcion del flujo alternativo]
- **FA2:** [Descripcion del flujo alternativo]

---

### Criterios de Aceptacion

#### Escenario 1: [Nombre del escenario - Happy Path]
```gherkin
GIVEN [contexto/precondicion]
WHEN [accion del usuario]
THEN [resultado esperado]
AND [resultado adicional]
```

#### Escenario 2: [Nombre del escenario - Caso alternativo]
```gherkin
GIVEN [contexto/precondicion]
WHEN [accion del usuario]
THEN [resultado esperado]
```

#### Escenario 3: [Nombre del escenario - Caso de error]
```gherkin
GIVEN [contexto/precondicion]
WHEN [accion del usuario]
THEN [mensaje de error esperado]
AND [comportamiento del sistema]
```

---

### Consideraciones Tecnicas

#### Backend
- [ ] Endpoint(s) requerido(s): `[METHOD] /api/v1/resource`
- [ ] Modelo de datos: [Cambios en esquema si aplica]
- [ ] Integraciones: [Servicios externos o microservicios involucrados]
- [ ] Eventos: [Eventos de dominio a publicar/consumir]
- [ ] Cache: [Estrategia de cache si aplica]

#### Frontend / Mobile
- [ ] Pantalla(s): [Lista de pantallas afectadas]
- [ ] Componentes: [Componentes nuevos o modificados]
- [ ] Estado: [Manejo de estado requerido]
- [ ] Navegacion: [Cambios en flujo de navegacion]

#### Infraestructura
- [ ] Feature flags: [Si requiere feature flag]
- [ ] Migraciones: [Migraciones de BD requeridas]
- [ ] Configuracion: [Variables de entorno o config nueva]

---

### Lineamientos UI/UX

#### Referencia de Diseno
- **Figma:** [Link al frame/componente en Figma]
- **Pantalla(s):** [Nombre de las pantallas en Figma]

#### Especificaciones
- **Breakpoints:** [Mobile | Tablet | Desktop]
- **Componentes del Design System:** [Lista de componentes a usar]
- **Estados de UI:** [Default | Hover | Active | Disabled | Loading | Error | Empty]
- **Animaciones/Transiciones:** [Descripcion si aplica]

#### Consideraciones de Accesibilidad
- [ ] Contraste de colores (WCAG AA)
- [ ] Labels para screen readers
- [ ] Navegacion por teclado
- [ ] Textos alternativos en imagenes

---

### Dependencias

| Tipo | Descripcion | Estado |
|------|-------------|--------|
| Funcional | [Historia bloqueante] | [Pendiente/En progreso/Completada] |
| Tecnica | [Servicio/API requerida] | [Pendiente/Disponible] |
| Diseno | [Pantalla en Figma] | [En diseno/Aprobado] |
| Externa | [Proveedor/API externa] | [Pendiente/Integrado] |

---

### Definition of Done
- [ ] Codigo implementado y revisado (PR aprobado)
- [ ] Tests unitarios (cobertura >= 80%)
- [ ] Tests de integracion
- [ ] QA aprobado en ambiente de staging
- [ ] Documentacion actualizada en Confluence
- [ ] Metricas/Logs configurados
- [ ] Feature flag configurado (si aplica)
- [ ] Diseno revisado y aprobado por UX

---

### Notas Adicionales
> Cualquier consideracion extra, riesgos identificados, o decisiones tomadas.
