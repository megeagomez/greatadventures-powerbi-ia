# GreatAdventures · Power BI con IA, Spec Kit y despliegue por pipeline

Material de la jornada del Cefire *«El ingeniero de datos en la era de la IA»*. Es un proyecto Power BI (PBIP) al que se le añade una funcionalidad nueva con un agente de IA, siguiendo prácticas de ingeniería de software:

> work item (requisito) → Spec Kit (especificación, plan, tareas) → **test primero** → rama de funcionalidad → push a `develop` → pipeline despliega en **DEV** → aceptación humana → pull request a `main` → pipeline despliega en **PROD** (con aprobación)

**Ejercicio:** añadir la medida *Retraso medio de cobro (días)* y una tarjeta en la página «Cobros y deuda», y llevarla hasta producción. Resultado esperado: vence el 1-abr y se paga el 10-may → **39 días**.

## Qué hay en el repositorio
| Ruta | Contenido |
|---|---|
| `powerbi/` | Modelo semántico (TMDL) e informe (PBIR) de ventas y cobros a revendedores. 7 páginas, ~50 medidas. |
| `powerbi/_generador/` | Scripts que generan el modelo y el informe (referencia; el ejercicio edita los ficheros TMDL/PBIR directamente). |
| `.specify/`, `.claude/skills/` | Spec Kit. `.specify/memory/constitution.md` son las reglas del proyecto: léelas antes de empezar. |
| `specs/001-modelo-ventas-cobros/` | Especificación del proyecto tal como está. |
| `azure-pipelines.yml`, `deploy-steps.yml` | Pipeline: `develop` → DEV; `main` → PROD con aprobación. |
| `scripts/ado.py` | Lee work items, comenta, cambia estado y crea pull requests en Azure DevOps. |
| `workitems/retraso-medio-cobro.md` | El requisito del ejercicio. |

## 0. Requisitos
- **Power BI Desktop** (última versión) con *Proyectos de Power BI (PBIP)* y *formato de definición de modelo semántico TMDL* activados en Opciones → Características en vista previa.
- **Git**, **Python 3.10+** y [**uv**](https://docs.astral.sh/uv/) (para Spec Kit: `uv tool install specify-cli --from git+https://github.com/github/spec-kit.git`).
- Un agente de IA con soporte de skills, por ejemplo **Claude Code**.
- Una organización de **Azure DevOps** (gratuita) con un proyecto y un repositorio Git.
- Una **app registration** en Microsoft Entra y **dos workspaces de Power BI/Fabric** (DEV y PROD) con capacidad que permita desplegar modelos (Pro, PPU o Fabric). Si no puedes crearlos, haz el ejercicio hasta el paso 5 y despliega a mano.

## 1. Clona y prepara tu repositorio
```bash
git clone https://github.com/megeagomez/greatadventures-powerbi-ia.git
cd greatadventures-powerbi-ia
```
Crea un repositorio vacío en tu Azure DevOps, cambia el remoto (`git remote set-url origin <tu-url>`) y sube dos ramas: `git push -u origin main` y `git branch develop && git push -u origin develop`.

## 2. Los datos
**Los datos no están en el repositorio.** El modelo importa 11 tablas con esquema `dbo` desde una base de datos llamada `gold` (parámetro `Base de datos gold`):

| Hechos | Dimensiones |
|---|---|
| `fact_ventas_revendedor` (IdPedido, IdProducto, IdRevendedor, IdTerritorio, IdVendedor, IdPromocion, FechaPedido, Cantidad, ImporteBruto, ImporteLinea, Coste, Portes, Impuestos) | `dim_fecha`, `dim_producto`, `dim_revendedor`, `dim_territorio`, `dim_vendedor`, `dim_promocion`, `dim_metodo_pago`, `dim_tramo_antiguedad` |
| `fact_cobros` (IdCobro, SalesOrderID, **FechaVencimiento**, **FechaPago**, Importe, MetodoPago) | |
| `fact_cuota_vendedor` (IdVendedor, FechaCuota, Cuota) | |

Las columnas exactas de cada tabla están en `powerbi/GreatAdventuresVentas.SemanticModel/definition/tables/*.tmdl` (`sourceColumn`). Puedes montarlas desde **AdventureWorks OLTP** en un lakehouse de Fabric (capas bronze/silver/gold) o directamente en un **SQL Server o Azure SQL**: el modelo usa `Sql.Database(servidor, base)`, así que sirve cualquier SQL. Para este ejercicio lo imprescindible es `fact_cobros` con fechas de pago variables (algunas vacías = sin pagar).

Después pon tu servidor en `powerbi/GreatAdventuresVentas.SemanticModel/definition/expressions.tmdl` (sustituye `TU-SERVIDOR.datawarehouse.fabric.microsoft.com`) y, si hace falta, el nombre de la base de datos.

## 3. Abre el proyecto
Abre `powerbi/GreatAdventuresVentas.pbip` con Power BI Desktop, inicia sesión y pulsa **Actualizar**. Comprueba que la página «Cobros y deuda» muestra datos.

## 4. Azure DevOps: work item, secreto y pipeline
1. **Work item.** Crea uno con el contenido de `workitems/retraso-medio-cobro.md` (descripción y criterios de aceptación). Puedes hacerlo a mano o con el script (ver paso 5).
2. **PAT.** En Azure DevOps → *User settings → Personal access tokens*: permisos *Work Items (Read & write)* y *Code (Read & write)*.
3. **Variables de entorno** en la terminal donde trabajarás con el agente (PowerShell):
   ```powershell
   $env:ADO_ORG="tu-organizacion"; $env:ADO_PROJECT="tu-proyecto"; $env:ADO_REPO="tu-repo"; $env:ADO_PAT="tu-pat"
   ```
4. **Service principal.** Un administrador del tenant debe activar *Service principals can use Fabric APIs*. Añade la app como **Miembro** o **Administrador** en los dos workspaces.
5. **Pipeline.** Sustituye en `azure-pipelines.yml` los marcadores `TU-TENANT-ID`, `TU-APP-ID`, `ID-WORKSPACE-DEV` e `ID-WORKSPACE-PROD`. En *Pipelines → New pipeline → Existing Azure Pipelines YAML file* elige `/azure-pipelines.yml`. En la pipeline, *Variables → New variable*: `FABRIC_CLIENT_SECRET` con el secreto de la app y **Keep this value secret** marcado. Nunca lo pongas en un fichero.
6. **Environments.** En *Pipelines → Environments* crea `dev` y `prod`; en `prod` añade *Approvals* con tu usuario.
7. Haz un push a `develop` para comprobar que se despliega en DEV antes de seguir.

Más detalle en `README-devops.md`.

## 5. El ejercicio con el agente
```powershell
python scripts/ado.py create "Retraso medio de cobro" workitems/retraso-medio-cobro.md   # añade --type Issue si tu proceso es Basic
```
Abre tu agente en la carpeta del repositorio y pega:

```
Trabaja con Spec Kit en este repo y respeta .specify/memory/constitution.md.
1. Lee con scripts/ado.py el work item "Retraso medio de cobro" de Azure DevOps (find y get). Esos son los requisitos.
2. Ejecuta /speckit-specify con ese work item (spec 002), luego /speckit-plan y /speckit-tasks. El test del caso de 39 días va primero.
3. Ejecuta /speckit-implement en la rama feature/002-retraso-medio-cobro: medida en el TMDL y tarjeta en el informe. No toques nada más.
4. Integra en develop y haz push: la pipeline despliega en DEV. Comenta el resultado en el work item y párate: la aceptación es mía.
```

## 6. Revisa y acepta (tu trabajo, no el del agente)
- Lee el `diff`: ¿solo cambia `Cobros.tmdl` y la página «Cobros y deuda»? ¿La medida respeta la convención del día de pago?
- Comprueba que el test del caso de 39 días existía **antes** que la medida y que pasa: `python -m unittest discover -s tests`.
- Abre el informe en el workspace DEV: la tarjeta aparece con datos y las otras cuatro no se han roto.

## 7. A producción
Cuando lo des por bueno, pide al agente:
```
Aceptado. Crea la pull request de develop a main para PROD, enlazada al work item, y actualiza su estado.
```
Aprueba la pull request en Azure DevOps y después el despliegue en el environment `prod`. Verifica la tarjeta en el workspace de PROD.

## Problemas frecuentes
| Síntoma | Causa probable |
|---|---|
| La pipeline falla con 401/403 al publicar | La app no es miembro del workspace, o falta activar las API de Fabric para service principals. |
| `Falta la variable de entorno ADO_PAT` | No definiste las variables en esa misma terminal. |
| El informe no se enlaza al modelo tras desplegar | Revisa `definition.pbir` del informe y vuelve a ejecutar la pipeline. |
| Power BI Desktop no abre el `.pbip` | Activa las vistas previas de PBIP y TMDL (paso 0). |

Versión inicial: etiqueta `v1.0.0`.
