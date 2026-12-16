# GreatAdventures · Power BI con IA, Spec Kit y despliegue por pipeline

Material de la jornada del Cefire *«El ingeniero de datos en la era de la IA»*. Es un proyecto Power BI (PBIP) que se desarrolla con un agente de IA siguiendo prácticas de ingeniería de software: requisitos en un work item, especificación con [Spec Kit](https://github.com/github/spec-kit), test primero, rama de funcionalidad, despliegue automático en DEV y pull request a PROD.

## Qué hay
| Carpeta | Contenido |
|---|---|
| `powerbi/` | Modelo semántico (TMDL) e informe (PBIR) de ventas y cobros a revendedores, sobre AdventureWorks. 7 páginas y unas 50 medidas. |
| `powerbi/_generador/` | Scripts que generan el modelo y el informe de forma determinista. |
| `.specify/`, `.claude/skills/` | Spec Kit y su configuración. `.specify/memory/constitution.md` son las reglas del proyecto. |
| `specs/001-modelo-ventas-cobros/` | Especificación del proyecto actual, registrada de forma retroactiva. |
| `azure-pipelines.yml`, `deploy-steps.yml` | Pipeline: `develop` → DEV, `main` → PROD con aprobación. Ver `README-devops.md`. |
| `scripts/ado.py` | Ayudante para leer work items y crear pull requests en Azure DevOps. |
| `workitems/` | Ejemplo de requisito para la siguiente funcionalidad. |

## Importante: los datos no están aquí
El modelo lee de la capa *gold* de un lakehouse de Microsoft Fabric con AdventureWorks, que no se incluye. Para abrirlo con datos tienes que crear tu propio lakehouse y cambiar el servidor en `powerbi/.../definition/expressions.tmdl` (`TU-SERVIDOR…`). Los identificadores de tenant, app y workspace de la pipeline también son marcadores (`TU-…`).

## Cómo seguir el ejercicio
1. Abre `powerbi/GreatAdventuresVentas.pbip` con Power BI Desktop (activa la vista previa de proyectos PBIP).
2. Lee `.specify/memory/constitution.md` y `specs/001-…`.
3. Crea un work item con `workitems/retraso-medio-cobro.md` y pide a tu agente que lo implemente con Spec Kit, test primero.

Versión inicial: etiqueta `v1.0.0`.
