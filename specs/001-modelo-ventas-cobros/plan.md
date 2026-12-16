# Plan: Modelo de ventas y cobros

- **Tecnología**: Power BI PBIP (TMDL + PBIR), modo Import sobre el SQL endpoint del lakehouse gold de Fabric.
- **Generación**: `powerbi/_generador/modelo.py` (modelo) e `informe.js` (informe) producen los ficheros TMDL/PBIR de forma determinista.
- **Estructura**: `powerbi/GreatAdventuresVentas.SemanticModel/definition/` (tablas, relaciones, medidas) y `powerbi/GreatAdventuresVentas.Report/definition/` (páginas y visuales).
- **Despliegue**: `azure-pipelines.yml` (DEV desde `develop`, PROD desde `main` con aprobación) con `fabric-cicd` y un service principal.
