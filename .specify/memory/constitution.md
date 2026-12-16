# Constitución de GreatAdventures (Power BI)

## Principios

### I. La definición es texto y vive en el repositorio
El modelo semántico (TMDL) y el informe (PBIR) se versionan como texto en `powerbi/`. Nada se cambia solo en el servicio: lo que no está en el repositorio no existe.

### II. Test primero (innegociable)
Toda medida nueva tiene un caso de prueba con el resultado esperado calculado fuera de la IA, escrito y revisado **antes** de implementarla. Las convenciones de límites (fechas, redondeos) se fijan por escrito.

### III. Las reglas de negocio mandan
Las medidas se definen por el requisito de negocio, no por conveniencia técnica. Cada medida lleva descripción, formato y carpeta de visualización.

### IV. Cambio mínimo
Una funcionalidad toca solo lo que necesita. No se modifican medidas ni páginas ajenas a la especificación.

### V. Despliegue solo por pipeline
Se despliega siempre desde la pipeline: rama `develop` → DEV (pruebas), rama `main` → PROD, esta última con aprobación. Ningún agente despliega por su cuenta ni aprueba su propio trabajo: la aceptación es de una persona.

## Flujo de trabajo
1. El requisito nace como *work item* en Azure DevOps (fuente de verdad del «qué»).
2. Spec Kit: `/speckit-specify` → `/speckit-plan` → `/speckit-tasks` → `/speckit-implement`.
3. Rama `feature/NNN-...` → integración en `develop` → despliegue en DEV → aceptación manual.
4. Pull request `develop` → `main` para PROD, enlazado al work item.

**Versión**: 1.0.0 | **Ratificada**: 2026-12-14 | **Última modificación**: 2026-12-14
