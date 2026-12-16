#!/usr/bin/env python3
"""Genera datos sintéticos (deterministas) para el modelo GreatAdventuresVentas.

Crea las 11 tablas de la capa gold que lee el modelo (esquema dbo) y las rellena.
Salida: datos/crear_datos_sqlserver.sql (SQL Server / Azure SQL) y datos/crear_datos_fabric.sql (Fabric Warehouse).
Uso:  python datos/generar_datos_sinteticos.py
Los datos son inventados: ni los nombres ni los importes corresponden a ninguna empresa real.
"""
import os, random, calendar
from datetime import date, timedelta

R = random.Random(2026)
AQUI = os.path.dirname(os.path.abspath(__file__))
INI, FIN_PEDIDOS, FIN_FECHA = date(2023, 1, 1), date(2025, 12, 31), date(2026, 12, 31)
N_PEDIDOS = 1800
VENCIMIENTO_DIAS = 30

# ---------------------------------------------------------------- dimensiones
TERRITORIOS = [(1, "Northwest", "US", "United States", "North America"), (2, "Northeast", "US", "United States", "North America"),
               (3, "Central", "US", "United States", "North America"), (4, "Southwest", "US", "United States", "North America"),
               (5, "Southeast", "US", "United States", "North America"), (6, "Canada", "CA", "Canada", "North America"),
               (7, "France", "FR", "France", "Europe"), (8, "Germany", "DE", "Germany", "Europe"),
               (9, "Australia", "AU", "Australia", "Pacific"), (10, "United Kingdom", "GB", "United Kingdom", "Europe")]

CATALOGO = {  # categoría -> subcategoría -> (nombres, precio mínimo, precio máximo, peso de venta)
    "Bikes": {"Mountain Bikes": (["Trail-100", "Trail-200", "Peak-300", "Peak-500"], 1100, 3200, 2),
              "Road Bikes": (["Sprint-150", "Sprint-350", "Aero-550", "Aero-750"], 1200, 3500, 2),
              "Touring Bikes": (["Voyager-1000", "Voyager-2000", "Voyager-3000"], 1400, 2800, 1)},
    "Components": {"Wheels": (["Rueda Pro", "Rueda Sport", "Rueda Ligera"], 80, 420, 4),
                   "Handlebars": (["Manillar Plano", "Manillar Curvo", "Manillar Carbono"], 35, 140, 3),
                   "Saddles": (["Sillín Confort", "Sillín Sport", "Sillín Gel"], 25, 120, 4)},
    "Clothing": {"Jerseys": (["Maillot Clásico", "Maillot Verano", "Maillot Térmico"], 30, 90, 6),
                 "Shorts": (["Culotte Básico", "Culotte Pro"], 35, 100, 5),
                 "Gloves": (["Guantes Cortos", "Guantes Largos"], 12, 40, 5)},
    "Accessories": {"Helmets": (["Casco Urban", "Casco Road", "Casco MTB"], 35, 110, 5),
                    "Lights": (["Luz Delantera", "Luz Trasera", "Kit de Luces"], 10, 55, 7),
                    "Locks": (["Candado en U", "Candado de Cable"], 15, 60, 4),
                    "Bottles and Cages": (["Bidón 600 ml", "Bidón 750 ml", "Portabidón"], 4, 16, 8)}}
COLORES = ["Black", "Red", "Blue", "Silver", "White", "Yellow", None]

PROMOCIONES = [(1, "Sin descuento", "No Discount", "No Discount", 0.00, 0, None, date(2022, 1, 1), date(2030, 12, 31)),
               (2, "Volumen 11-14", "Volume Discount", "Reseller", 0.02, 11, 14, date(2022, 1, 1), date(2030, 12, 31)),
               (3, "Volumen 15-24", "Volume Discount", "Reseller", 0.05, 15, 24, date(2022, 1, 1), date(2030, 12, 31)),
               (4, "Volumen 25-40", "Volume Discount", "Reseller", 0.10, 25, 40, date(2022, 1, 1), date(2030, 12, 31)),
               (5, "Rebajas de primavera 2024", "Seasonal Discount", "Reseller", 0.10, 0, None, date(2024, 3, 1), date(2024, 4, 30)),
               (6, "Rebajas de otoño 2025", "Seasonal Discount", "Reseller", 0.15, 0, None, date(2025, 9, 15), date(2025, 10, 31)),
               (7, "Liquidación de producto descatalogado", "Discontinued Product", "Customer", 0.20, 0, None, date(2024, 9, 1), date(2024, 12, 31))]

METODOS = [("Transferencia", "Transferencia bancaria"), ("Pagaré", "Efecto comercial"), ("Confirming", "Confirming bancario"),
           ("Recibo domiciliado", "Adeudo directo SEPA")]
TRAMOS = [(1, "0–30 días", 0, 30), (2, "31–60 días", 31, 60), (3, "61–90 días", 61, 90), (4, "Más de 90 días", 91, None)]

NOMBRES_TIENDA = ["Bicicletas", "Ciclos", "Pedales", "Rueda Libre", "Bike Center", "Deportes", "Cycle Hub", "Velocity", "Mountain Gear", "Tour Shop"]
APELLIDOS = ["Alba", "Norte", "Sur", "Mediterráneo", "Atlántico", "Central", "Imperial", "Rápido", "Verde", "Azul", "Plata", "Oro"]
CIUDADES = {"United States": [("Seattle", "Washington"), ("Boston", "Massachusetts"), ("Chicago", "Illinois"), ("Phoenix", "Arizona"), ("Atlanta", "Georgia")],
            "Canada": [("Toronto", "Ontario"), ("Vancouver", "British Columbia")], "France": [("Lyon", "Rhône"), ("Toulouse", "Haute-Garonne")],
            "Germany": [("Hamburg", "Hamburg"), ("München", "Bayern")], "Australia": [("Sydney", "New South Wales"), ("Melbourne", "Victoria")],
            "United Kingdom": [("Manchester", "England"), ("Bristol", "England")]}
VENDEDORES = ["Lucía Navarro", "Marcos Ibáñez", "Elena Ruiz", "Pablo Ferrer", "Carmen Soler", "Andrés Pons", "Irene Costa", "Hugo Marín",
              "Sofía Lara", "Diego Gil", "Marta Vidal", "Raúl Peña"]

def d(x): return f"'{x.isoformat()}'" if x else "NULL"
def s(x): return "NULL" if x is None else "'" + str(x).replace("'", "''") + "'"
def n(x): return "NULL" if x is None else (f"{x:.4f}" if isinstance(x, float) else str(x))

# productos
productos, pid = [], 100
for cat, subs in CATALOGO.items():
    for sub, (nombres, pmin, pmax, peso) in subs.items():
        for nom in nombres:
            pid += 1
            precio = round(R.uniform(pmin, pmax), 2)
            productos.append(dict(id=pid, cod=f"GA-{pid}", nombre=nom, sub=sub, cat=cat, color=R.choice(COLORES), precio=precio,
                                  coste=round(precio * R.uniform(0.52, 0.68), 2), ini=date(R.choice([2021, 2022]), R.randint(1, 12), 1), fin=None, peso=peso))
for p in R.sample(productos, 3):   # algunos descatalogados
    p["fin"] = date(2025, R.randint(1, 12), 28)

revendedores = []
for i in range(1, 61):
    pais = R.choice(list(CIUDADES)); ciudad, prov = R.choice(CIUDADES[pais])
    revendedores.append((i, f"{R.choice(NOMBRES_TIENDA)} {R.choice(APELLIDOS)} {ciudad}", ciudad, prov, pais))
vendedores = [(i + 1, nombre, round(R.uniform(150000, 320000), 2), round(R.uniform(0.005, 0.02), 4)) for i, nombre in enumerate(VENDEDORES)]

# ---------------------------------------------------------------- hechos
def promo_para(cantidad, f):
    for pr in PROMOCIONES[5:]:
        if pr[7] <= f <= pr[8] and R.random() < 0.35: return pr
    for pr in PROMOCIONES[4:5]:
        if pr[7] <= f <= pr[8] and R.random() < 0.35: return pr
    if cantidad >= 25: return PROMOCIONES[3]
    if cantidad >= 15: return PROMOCIONES[2]
    if cantidad >= 11: return PROMOCIONES[1]
    return PROMOCIONES[0]

dias = (FIN_PEDIDOS - INI).days
pesos = [p["peso"] for p in productos]
lineas, cobros, pedidos = [], [], []
caso_hecho = False
id_pedido = 43000
fechas_pedido = sorted(INI + timedelta(days=int(R.betavariate(1.6, 1.4) * dias)) for _ in range(N_PEDIDOS - 1))
fechas_pedido.append(date(2025, 3, 2))          # pedido del caso de prueba (vence 1-abr, se paga 10-may)
fechas_pedido.sort()
for fecha in fechas_pedido:
    id_pedido += 1
    rev = R.choice(revendedores); terr = R.choice(TERRITORIOS)[0]; ven = R.choice(vendedores)[0]
    ls = []
    for _ in range(R.choice([1, 1, 2, 2, 3, 4])):
        p = R.choices(productos, weights=pesos)[0]
        cant = R.choice([1, 2, 3, 5, 8, 12, 16, 20, 30]) if p["peso"] >= 4 else R.choice([1, 1, 2, 3, 4, 6])
        pr = promo_para(cant, fecha)
        bruto = round(p["precio"] * cant, 2); neto = round(bruto * (1 - pr[4]), 2)
        ls.append([id_pedido, p["id"], rev[0], terr, ven, pr[0], fecha, cant, bruto, neto, round(p["coste"] * cant, 2), 0.0, 0.0])
    total = sum(l[9] for l in ls); portes = round(total * R.uniform(0.02, 0.03), 2); imp = round(total * 0.08, 2)
    for l in ls:
        w = l[9] / total
        l[11] = round(portes * w, 2); l[12] = round(imp * w, 2)
    lineas += ls
    importe = round(sum(l[9] + l[11] + l[12] for l in ls), 2)
    venc = fecha + timedelta(days=VENCIMIENTO_DIAS)
    r = R.random()
    if r < 0.05: retraso = None                                   # sin pagar
    elif r < 0.55: retraso = R.randint(-4, 10)
    elif r < 0.80: retraso = R.randint(11, 30)
    elif r < 0.92: retraso = R.randint(31, 60)
    else: retraso = R.randint(61, 90)
    pago = None if retraso is None else venc + timedelta(days=retraso)
    if fecha == date(2025, 3, 2) and not caso_hecho:            # caso de prueba: 39 días de retraso
        pago, caso_hecho = date(2025, 5, 10), True
    metodo = R.choices([m[0] for m in METODOS], weights=[5, 2, 2, 3])[0]
    cobros.append((f"COB-{id_pedido}", id_pedido, venc, pago, importe, metodo))

# cuotas trimestrales: ventas reales del vendedor ese trimestre por un factor
ventas_vt = {}
for l in lineas:
    q = (l[6].year, (l[6].month - 1) // 3); ventas_vt[(l[4], q)] = ventas_vt.get((l[4], q), 0) + l[9]
cuotas = []
for v in vendedores:
    for y in (2023, 2024, 2025):
        for q in range(4):
            base = ventas_vt.get((v[0], (y, q)), 0) or 20000
            cuotas.append((v[0], date(y, q * 3 + 1, 1), round(base * R.uniform(0.8, 1.2), -2)))

# calendario
M = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"]
A = ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"]
S = ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"]
fechas, f = [], INI
while f <= FIN_FECHA:
    t = (f.month - 1) // 3 + 1
    fechas.append((f, f.year, t, f"T{t}", f.month, M[f.month - 1], f.year * 100 + f.month, f"{A[f.month - 1]} {f.year}", f.year * 10 + t,
                   f"T{t} {f.year}", f.day, f.isoweekday(), S[f.weekday()], 1 if f.weekday() >= 5 else 0,
                   date(f.year, f.month, calendar.monthrange(f.year, f.month)[1])))
    f += timedelta(days=1)

# ---------------------------------------------------------------- SQL
def esquema(fabric):
    T = "VARCHAR" if fabric else "NVARCHAR"; B = "BIT"
    return [
     ("dim_fecha", f"Fecha DATE, Anio INT, Trimestre INT, NombreTrimestre {T}(10), Mes INT, NombreMes {T}(20), AnioMes INT, NombreAnioMes {T}(20), AnioTrimestre INT, NombreAnioTrimestre {T}(20), Dia INT, DiaSemana INT, NombreDiaSemana {T}(20), EsFinDeSemana {B}, FinDeMes DATE", fechas, None),
     ("dim_producto", f"IdProducto INT, CodigoProducto {T}(20), Producto {T}(100), Subcategoria {T}(60), Categoria {T}(60), Color {T}(30), PrecioTarifa DECIMAL(19,4), CosteEstandar DECIMAL(19,4), FechaInicioVenta DATE, FechaFinVenta DATE",
      [(p["id"], p["cod"], p["nombre"], p["sub"], p["cat"], p["color"], p["precio"], p["coste"], p["ini"], p["fin"]) for p in productos], None),
     ("dim_revendedor", f"IdRevendedor INT, Revendedor {T}(150), Ciudad {T}(80), Provincia {T}(80), Pais {T}(60)", revendedores, None),
     ("dim_territorio", f"IdTerritorio INT, Territorio {T}(60), CodigoPais {T}(5), Pais {T}(60), Grupo {T}(40)", TERRITORIOS, None),
     ("dim_vendedor", f"IdVendedor INT, Vendedor {T}(100), CuotaVentas DECIMAL(19,4), PorcentajeComision DECIMAL(19,4)", vendedores, None),
     ("dim_promocion", f"IdPromocion INT, Promocion {T}(100), TipoPromocion {T}(60), CategoriaPromocion {T}(40), PorcentajeDescuento DECIMAL(19,4), CantidadMinima INT, CantidadMaxima INT, FechaInicio DATE, FechaFin DATE", PROMOCIONES, None),
     ("dim_metodo_pago", f"MetodoPago {T}(40), Instrumento {T}(60)", METODOS, None),
     ("dim_tramo_antiguedad", f"IdTramo INT, Tramo {T}(40), DiasDesde INT, DiasHasta INT", TRAMOS, None),
     ("fact_ventas_revendedor", "IdPedido INT, IdProducto INT, IdRevendedor INT, IdTerritorio INT, IdVendedor INT, IdPromocion INT, FechaPedido DATE, Cantidad INT, ImporteBruto DECIMAL(19,4), ImporteLinea DECIMAL(19,4), Coste DECIMAL(19,4), Portes DECIMAL(19,4), Impuestos DECIMAL(19,4)", lineas, None),
     ("fact_cobros", f"IdCobro {T}(30), SalesOrderID INT, FechaVencimiento DATE, FechaPago DATE, Importe DECIMAL(19,4), MetodoPago {T}(40)", cobros, None),
     ("fact_cuota_vendedor", "IdVendedor INT, FechaCuota DATE, Cuota DECIMAL(19,4)", cuotas, None)]

def lit(v):
    if v is None: return "NULL"
    if isinstance(v, date): return d(v)
    if isinstance(v, bool): return "1" if v else "0"
    if isinstance(v, (int, float)): return n(v)
    return s(v)

def escribe(destino, fabric):
    out = [f"-- GreatAdventures · datos sintéticos ({destino}). Generado por datos/generar_datos_sinteticos.py. Datos inventados.",
           "-- Crea las tablas dbo.* que lee el modelo Power BI. Se puede ejecutar varias veces (borra y recrea).", ""]
    for nombre, cols, filas, _ in esquema(fabric):
        out += [f"DROP TABLE IF EXISTS dbo.{nombre};", f"CREATE TABLE dbo.{nombre} ({cols});"]
        for i in range(0, len(filas), 500):
            lote = ",\n".join("(" + ", ".join(lit(v) for v in fila) + ")" for fila in filas[i:i + 500])
            out.append(f"INSERT INTO dbo.{nombre} VALUES\n{lote};")
        out.append("")
    out += ["-- Comprobación rápida", "SELECT 'fact_ventas_revendedor' AS tabla, COUNT(*) AS filas FROM dbo.fact_ventas_revendedor",
            "UNION ALL SELECT 'fact_cobros', COUNT(*) FROM dbo.fact_cobros", "UNION ALL SELECT 'dim_fecha', COUNT(*) FROM dbo.dim_fecha;",
            "-- Caso de prueba del retraso de cobro: vence 2025-04-01, pago 2025-05-10 -> 39 días",
            "SELECT IdCobro, FechaVencimiento, FechaPago, DATEDIFF(DAY, FechaVencimiento, FechaPago) AS Dias FROM dbo.fact_cobros WHERE FechaVencimiento = '2025-04-01' AND FechaPago = '2025-05-10';"]
    ruta = os.path.join(AQUI, f"crear_datos_{destino}.sql")
    with open(ruta, "w", encoding="utf-8", newline="\n") as fh: fh.write("\n".join(out) + "\n")
    print(ruta, f"{os.path.getsize(ruta)/1024:.0f} KB")

if __name__ == "__main__":
    escribe("sqlserver", False); escribe("fabric", True)
    print(len(lineas), "líneas de venta,", len(cobros), "cobros,", sum(1 for c in cobros if c[3] is None), "sin pagar")
