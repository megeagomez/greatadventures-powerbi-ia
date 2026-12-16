**Como** Javier Molina (Tesorería) **quiero** ver el retraso medio de cobro en días **para** saber cuánto tardan en pagarnos los revendedores respecto al vencimiento.

Detalle:
- Nueva medida «Retraso medio de cobro (días)» en la tabla Cobros, carpeta de visualización «Cobros y deuda».
- Es la media de (FechaPago − FechaVencimiento) solo de las facturas pagadas. Las facturas sin pagar no cuentan.
- Convención: el día del pago no cuenta (vence el 1 de abril y se paga el 10 de mayo = 39 días).
- Nueva tarjeta en la página «Cobros y deuda», alineada con las existentes.
- No modificar otras medidas ni páginas.

## Criterios de aceptación
- Vence 1-abr y pago 10-may devuelve 39 días.
- Una factura sin pagar no afecta al resultado.
- Formato con un decimal, con descripción.
- La tarjeta se ve en la página «Cobros y deuda» en DEV con datos.
