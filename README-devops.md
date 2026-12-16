# Pipeline de despliegue (GreatAdventuresVentas)

Ficheros: `azure-pipelines.yml` (raíz del repo) y `deploy-steps.yml`.

## Pasos manuales, una sola vez
1. **Tenant de Power BI/Fabric** (admin): activar *Service principals can use Fabric APIs* y permitir que la app (o un grupo de seguridad que la contenga) lo use.
2. **Workspaces**: añadir la app de tu app registration como **Miembro** o **Administrador** en el workspace de DEV y en el de PROD.
3. **Azure DevOps → Pipelines → New pipeline** → repo `PyUploaderDocker` → *Existing YAML* → `/azure-pipelines.yml`.
4. **Secreto**: Pipelines → la pipeline → *Edit* → *Variables* → *New variable* → nombre `FABRIC_CLIENT_SECRET`, pegar el valor, marcar **Keep this value secret**. (Nunca en el YAML ni en el repo.)
5. **Environments** (Pipelines → Environments): crear `dev` y `prod`; en `prod`, *Approvals and checks* → añadirte como aprobador.
6. Poner el ID del workspace de PROD en `workspaceProd` del YAML.
