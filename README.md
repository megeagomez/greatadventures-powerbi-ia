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
| `datos/` | Datos sintéticos: script generador y SQL listo para SQL Server/Azure SQL y para Fabric Warehouse. |
| `azure-pipelines.yml`, `deploy-steps.yml` | Pipeline de Azure DevOps: `develop` → DEV; `main` → PROD con aprobación. |
| `.github/workflows/desplegar.yml` | La misma pipeline con GitHub Actions (alternativa). |
| `scripts/ado.py` | (Solo Azure DevOps) lee work items, comenta, cambia estado y crea pull requests. |
| `workitems/retraso-medio-cobro.md` | El requisito del ejercicio. |
| `presentacion/` | Diapositivas de la charla del Cefire: versión HTML (abrir en el navegador) y PowerPoint. |

## 0. Requisitos
- **Power BI Desktop** (última versión) con *Proyectos de Power BI (PBIP)* y *formato de definición de modelo semántico TMDL* activados en Opciones → Características en vista previa.
- **Git**, **Python 3.10+** y [**uv**](https://docs.astral.sh/uv/) (para Spec Kit: `uv tool install specify-cli --from git+https://github.com/github/spec-kit.git`).
- Un agente de IA con soporte de skills, por ejemplo **Claude Code**.
- **Una de las dos plataformas** (elige una): una organización de **Azure DevOps** (gratuita) con proyecto y repositorio Git, o una cuenta de **GitHub** con [`gh`](https://cli.github.com/) instalado.
- Un **SQL Server, Azure SQL o Fabric Warehouse** para los datos, y `sqlcmd` (o SSMS / Azure Data Studio).
- Una **app registration** en Microsoft Entra y **dos workspaces de Power BI/Fabric** (DEV y PROD) con capacidad que permita desplegar modelos (Pro, PPU o Fabric). Si no puedes crearlos, haz el ejercicio hasta el paso 5 y despliega a mano.

## 1. Clona y prepara tu repositorio
```bash
git clone https://github.com/megeagomez/greatadventures-powerbi-ia.git
cd greatadventures-powerbi-ia
```
Si usas **GitHub**, haz un *fork* y clona el tuyo; si usas **Azure DevOps**, crea un repositorio vacío en tu organización, cambia el remoto (`git remote set-url origin <tu-url>`) y sube dos ramas: `git push -u origin main` y `git branch develop && git push -u origin develop`.

## 2. Los datos (sintéticos)
El modelo importa 11 tablas `dbo.*` de una base de datos llamada `gold`. En `datos/` tienes todo lo necesario para crearlas con **datos inventados** (1.800 pedidos, ~3.900 líneas, 60 revendedores, 12 comerciales, 2023-2025; el ~5 % de las facturas sin pagar y retrasos de pago variados). Incluye el caso del ejercicio: una factura que vence el 1-abr-2025 y se paga el 10-may-2025.

1. Crea una base de datos vacía llamada `gold` (o usa otro nombre y cámbialo en `expressions.tmdl`, parámetro `Base de datos gold`).
2. Ejecuta el script que corresponda:
   ```powershell
   # SQL Server / Azure SQL (el -f 65001 es necesario por los acentos)
   sqlcmd -S tu-servidor -d gold -E -C -f 65001 -i datos/crear_datos_sqlserver.sql            # autenticación integrada
   sqlcmd -S tu-servidor.database.windows.net -d gold -U usuario -P contraseña -f 65001 -i datos/crear_datos_sqlserver.sql   # Azure SQL

   # Fabric Warehouse llamado gold (autenticación Microsoft Entra)
   sqlcmd -S tu-endpoint.datawarehouse.fabric.microsoft.com -d gold -G -f 65001 -i datos/crear_datos_fabric.sql
   ```
   El script se puede repetir: borra y recrea las tablas. Termina con unas comprobaciones; la última debe mostrar `Dias = 39`.
3. Pon tu servidor en `powerbi/GreatAdventuresVentas.SemanticModel/definition/expressions.tmdl` (sustituye `TU-SERVIDOR.datawarehouse.fabric.microsoft.com` por tu servidor, p. ej. `localhost` o `tu-servidor.database.windows.net`).

Para regenerar los datos o cambiar el tamaño: `python datos/generar_datos_sinteticos.py` (las constantes están al principio; la semilla fija hace que salga siempre lo mismo).

## 3. Abre el proyecto
Abre `powerbi/GreatAdventuresVentas.pbip` con Power BI Desktop, inicia sesión y pulsa **Actualizar**. Comprueba que la página «Cobros y deuda» muestra datos.

## 4. Plataforma de DevOps (elige A o B)

### A) Azure DevOps: work item, secreto y pipeline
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

### B) GitHub: issue y GitHub Actions
1. Sube el proyecto a **tu propio repositorio de GitHub** (haz un *fork* o crea uno nuevo con las ramas `main` y `develop`).
2. **Issue** (el requisito): `gh issue create --title "Retraso medio de cobro" --body-file workitems/retraso-medio-cobro.md`. Anota el número.
3. **App y workspaces**: igual que en A, puntos 4 de «Service principal» (tenant, app como Miembro/Administrador en DEV y PROD).
4. **Settings → Secrets and variables → Actions**: *Variables* `TENANT_ID`, `CLIENT_ID`, `WORKSPACE_DEV`, `WORKSPACE_PROD`; *Secret* `FABRIC_CLIENT_SECRET`.
5. **Settings → Environments**: crea `dev` y `prod`; en `prod` activa *Required reviewers* y añádete.
6. El workflow `.github/workflows/desplegar.yml` se activa solo: `develop` despliega en `dev` y `main` en `prod` tras tu aprobación. Si no has definido `TENANT_ID`, el despliegue se omite sin fallar. Prueba con un push a `develop` y mira la pestaña *Actions*.

## 5. El ejercicio con el agente
```powershell
python scripts/ado.py create "Retraso medio de cobro" workitems/retraso-medio-cobro.md   # añade --type Issue si tu proceso es Basic
```
**Azure DevOps:** abre tu agente en la carpeta del repositorio y pega:

```
Trabaja con Spec Kit en este repo y respeta .specify/memory/constitution.md.
1. Lee con scripts/ado.py el work item "Retraso medio de cobro" de Azure DevOps (find y get). Esos son los requisitos.
2. Ejecuta /speckit-specify con ese work item (spec 002), luego /speckit-plan y /speckit-tasks. El test del caso de 39 días va primero.
3. Ejecuta /speckit-implement en la rama feature/002-retraso-medio-cobro: medida en el TMDL y tarjeta en el informe. No toques nada más.
4. Integra en develop y haz push: la pipeline despliega en DEV. Comenta el resultado en el work item y párate: la aceptación es mía.
```

**GitHub:** el mismo prompt cambiando el paso 1 por: *«Lee con `gh issue view <número>` la issue de GitHub y úsala como requisito»* (y en el paso 4: *«comenta el resultado en la issue con `gh issue comment`»*). No necesitas `scripts/ado.py`.

## 6. Revisa y acepta (tu trabajo, no el del agente)
- Lee el `diff`: ¿solo cambia `Cobros.tmdl` y la página «Cobros y deuda»? ¿La medida respeta la convención del día de pago?
- Comprueba que el test del caso de 39 días existía **antes** que la medida y que pasa: `python -m unittest discover -s tests`.
- Si tu repositorio tiene la carpeta `tests/` del ejercicio, ejecútala en local; la pipeline la ejecuta también antes de desplegar.
- Abre el informe en el workspace DEV: la tarjeta aparece con datos y las otras cuatro no se han roto.

## 7. A producción
Cuando lo des por bueno, pide al agente:
```
Aceptado. Crea la pull request de develop a main para PROD, enlazada al work item, y actualiza su estado.
```
En GitHub: *«… crea la pull request con `gh pr create --base main --head develop`, enlazada a la issue (`Closes #N`)»*. Aprueba la pull request, fusiónala y después aprueba el despliegue en el environment `prod` (Azure DevOps: *Approvals*; GitHub: *Review deployments*). Verifica la tarjeta en el workspace de PROD.

## Problemas frecuentes
| Síntoma | Causa probable |
|---|---|
| La pipeline falla con 401/403 al publicar | La app no es miembro del workspace, o falta activar las API de Fabric para service principals. |
| `Falta la variable de entorno ADO_PAT` | No definiste las variables en esa misma terminal. |
| Los acentos salen rotos en la base | Ejecuta `sqlcmd` con `-f 65001`. |
| En GitHub el job `desplegar` no se ejecuta | Falta la variable `TENANT_ID` (a propósito, para no fallar en repos sin configurar). |
| El informe no se enlaza al modelo tras desplegar | Revisa `definition.pbir` del informe y vuelve a ejecutar la pipeline. |
| Power BI Desktop no abre el `.pbip` | Activa las vistas previas de PBIP y TMDL (paso 0). |

Versiones: `v1.0.0` (inicial) y `v1.1.0` (datos sintéticos y GitHub Actions).
