# Especificación: Modelo de ventas y cobros GreatAdventures

**Rama**: `001-modelo-ventas-cobros` | **Estado**: Implementada (registrada retroactivamente el 2026-12-14)
**Origen**: modelo semántico `GreatAdventuresVentas` sobre la capa gold de Fabric (AdventureWorks, canal de revendedores).

## Escenarios de usuario

### Historia 1 — Dirección Comercial ve las ventas y el margen (P1)
Lucía Herrera (Dirección Comercial) consulta ventas netas, margen bruto y crecimiento frente al año anterior por producto, revendedor y territorio.
**Aceptación**: Dado un periodo, cuando filtra por territorio, entonces ve ventas netas, margen bruto, % de crecimiento y ventas YTD coherentes con la capa gold.

### Historia 2 — Tesorería controla cobros y deuda (P1)
Javier Molina (Tesorería) pregunta «¿cuánto me debían en cada momento?».
**Aceptación**: Dada una fecha de corte, la deuda vencida pendiente es el importe de facturas con vencimiento ≤ corte y sin pago, o con pago posterior al corte. Se muestra por tramos de antigüedad (0–30, 31–60, 61–90, más de 90 días).

### Historia 3 — Seguimiento de cuotas y comerciales (P2)
Ver % de cumplimiento de cuota, desviación, comerciales que cumplen y comisión estimada.

## Requisitos
- **FR-001**: El modelo expone ~50 medidas agrupadas en carpetas (Ventas, Cobros y deuda, Cuotas…) con descripción y formato.
- **FR-002**: La tabla `Cobros` no tiene relación con `Fecha`; la deuda se calcula con una fecha de corte (`MAX('Fecha'[Fecha])`).
- **FR-003**: El informe tiene 7 páginas: Portada, Resumen ejecutivo, Producto y rentabilidad, Revendedores, Comerciales y territorios, Cobros y deuda, Antigüedad de la deuda.
- **FR-004**: Los importes están en dólares (AdventureWorks).

## Criterios de éxito
- Las cifras del informe reconcilian con la capa gold.
- La deuda esperada a fin de mes coincide con el cálculo independiente en Python (37 de 37 fines de mes).
