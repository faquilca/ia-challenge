# ia-challenge

Pipeline inicial de ingesta para las tablas `customers`, `products`, `sales` y `shops` desde MySQL.
El flujo construye un dataset analitico `comercial` y lo almacena en formato Parquet.

## Configuracion

1. Crear un entorno virtual.
2. Instalar dependencias:

```bash
pip install -r requirements.txt
```

3. Copiar `.env.example` a `.env` y completar las credenciales reales de MySQL.

Las credenciales no se guardan en el codigo ni deben subirse al repositorio.

## Ejecutar ingesta

```bash
python -m src.main
```

La ingesta agrega columnas tecnicas de trazabilidad a cada DataFrame:

- `__source_system`
- `__source_database`
- `__source_table`
- `__source_query_file`
- `__extracted_at_utc`

Si `save_raw_parquet` esta activo en `config/settings.yaml`, cada tabla se guarda en `data/raw/<tabla>.parquet`.

El dataset analitico final se guarda en:

```text
data/processed/comercial.parquet
```

## Modelo comercial

El grano del dataset `comercial` es una fila por registro de `sales`.
`sales` se usa como tabla de hechos y se enriquece con dimensiones de clientes, productos y tiendas.

Joins aplicados:

- `sales.customer_id` con `customers.customer_id`
- `sales.product_id` con `products.product_id`
- `sales.shop_id` con `shops.shop_id`

El resultado usa nombres claros como `sale_total_amount`, `customer_name`, `product_category` y `shop_city`.
Tambien incluye banderas de control de calidad: `has_customer_match`, `has_product_match` y `has_shop_match`.
