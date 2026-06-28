# ia-challenge

Proyecto de ingesta, transformacion y visualizacion de datos comerciales desde una base de datos MySQL.

El flujo extrae tablas operacionales, construye un dataset analitico llamado `comercial`, lo guarda en formato Parquet y genera un dashboard HTML con indicadores de ventas.

## Flujo Realizado

El proceso implementado sigue estas etapas:

1. **Configuracion del proyecto**
   - Las credenciales de conexion se leen desde variables de entorno.
   - La configuracion general se define en `config/settings.yaml`.
   - Las consultas SQL se almacenan en la carpeta `sql/`.

2. **Ingesta desde MySQL**
   - El pipeline se conecta a MySQL usando SQLAlchemy y PyMySQL.
   - Cada tabla se extrae mediante su archivo SQL correspondiente.
   - Durante la extraccion se agregan columnas tecnicas de trazabilidad.

3. **Persistencia de datos raw**
   - Si `save_raw_parquet` esta habilitado en `config/settings.yaml`, cada tabla extraida se guarda en:

```text
data/raw/<tabla>.parquet
```

4. **Construccion del dataset comercial**
   - La tabla `sales` se usa como tabla de hechos.
   - Las tablas de clientes, productos y tiendas se integran como dimensiones.
   - El resultado se guarda como:

```text
data/processed/comercial.parquet
```

5. **Generacion del dashboard**
   - A partir del dataset `comercial` se calcularon los agregados necesarios para el analisis.
   - El dashboard final esta disponible en:

```text
index.html
```

## Tablas de Origen

El proyecto utiliza las siguientes tablas desde MySQL:

- `customers`: informacion de clientes.
- `products`: catalogo de productos.
- `sales`: registros transaccionales de ventas.
- `shops`: informacion de tiendas o sucursales.

Los archivos SQL usados para extraer estas tablas estan en:

```text
sql/extract_customers.sql
sql/extract_products.sql
sql/extract_sales.sql
sql/extract_shops.sql
```

## Dataset `comercial`

El dataset `comercial` es la tabla analitica principal del proyecto.

Su grano es **una fila por venta registrada en `sales`**. A partir de esa venta se incorporan atributos descriptivos de clientes, productos y tiendas.

Joins aplicados:

- `sales.cod_cliente` con `customers.id_cliente`
- `sales.cod_producto` con `products.id_producto`
- `sales.cod_sucursal` con `shops.id_sucursal`

El dataset final contiene campos normalizados como:

- `sale_id`
- `sale_date`
- `sale_quantity`
- `sale_unit_price`
- `sale_total_amount`
- `customer_name`
- `product_name`
- `product_brand`
- `shop_name`
- `shop_city`

Tambien incluye banderas de control para validar si cada venta encontro coincidencia en sus dimensiones:

- `has_customer_match`
- `has_product_match`
- `has_shop_match`

## Dashboard HTML

El archivo final del dashboard se encuentra en:

```text
index.html
```

El dashboard incluye:

- KPI del total vendido.
- Tendencia diaria de ventas de los ultimos 30 dias disponibles en el dataset.
- Participacion de ventas por tienda en grafico de pastel.
- Ventas por producto en grafico de barras.

La visualizacion usa `Chart.js` mediante CDN, por lo que el archivo puede abrirse directamente en un navegador con conexion a internet.

## Ejecucion

Instalar dependencias:

```bash
pip install -r requirements.txt
```

Configurar las credenciales:

```bash
cp .env.example .env
```

Luego completar las variables de conexion en `.env`.

Ejecutar el pipeline:

```bash
python -m src.main
```

## Salidas Generadas

Las principales salidas del proyecto son:

```text
data/raw/customers.parquet
data/raw/products.parquet
data/raw/sales.parquet
data/raw/shops.parquet
data/processed/comercial.parquet
index.html
```

## Trazabilidad

Durante la ingesta se agregan columnas tecnicas que permiten identificar el origen de cada extraccion:

- `__source_system`
- `__source_database`
- `__source_table`
- `__source_query_file`
- `__extracted_at_utc`

Estas columnas facilitan auditoria, depuracion y seguimiento del flujo de datos.
