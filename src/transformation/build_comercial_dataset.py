import logging

import pandas as pd


logger = logging.getLogger(__name__)

TRACE_COLUMNS = {
    "__source_system",
    "__source_database",
    "__source_table",
    "__source_query_file",
    "__extracted_at_utc",
}

SALES_COLUMNS = {
    "sale_id": ["sale_id", "sales_id", "id_sale", "id_sales", "order_id", "transaction_id", "cod_factura", "id"],
    "sale_date": ["sale_date", "sales_date", "date", "order_date", "transaction_date", "fecha_venta", "created_at"],
    "customer_id": ["customer_id", "id_customer", "id_cliente", "client_id", "id_client", "cod_cliente", "customer"],
    "product_id": ["product_id", "id_product", "id_producto", "item_id", "id_item", "cod_producto", "product"],
    "shop_id": ["shop_id", "id_shop", "id_sucursal", "store_id", "id_store", "cod_sucursal", "shop"],
    "sale_quantity": ["quantity", "qty", "units", "items", "cantidad", "sale_quantity"],
    "sale_unit_price": ["unit_price", "price", "precio_unitario", "sale_price", "gross_price"],
    "sale_discount_amount": ["discount_amount", "discount", "sale_discount"],
    "sale_total_amount": ["total_amount", "amount", "total", "sales_amount", "revenue"],
    "sale_status": ["status", "sale_status", "order_status"],
}

CUSTOMER_COLUMNS = {
    "customer_id": ["customer_id", "id_customer", "id_cliente", "client_id", "id_client", "id"],
    "customer_name": ["customer_name", "name", "nombre", "full_name", "client_name"],
    "customer_segment": ["segment", "customer_segment", "type", "customer_type"],
    "customer_city": ["city", "customer_city"],
    "customer_region": ["region", "state", "customer_region"],
    "customer_country": ["country", "customer_country"],
}

PRODUCT_COLUMNS = {
    "product_id": ["product_id", "id_product", "id_producto", "item_id", "id_item", "id"],
    "product_name": ["product_name", "name", "nombre_producto", "item_name"],
    "product_category": ["category", "product_category"],
    "product_subcategory": ["subcategory", "sub_category", "product_subcategory"],
    "product_brand": ["brand", "marca", "product_brand"],
    "product_unit_cost": ["unit_cost", "cost", "product_cost"],
    "product_list_price": ["list_price", "price", "precio_unitario", "product_price"],
}

SHOP_COLUMNS = {
    "shop_id": ["shop_id", "id_shop", "id_sucursal", "store_id", "id_store", "id"],
    "shop_name": ["shop_name", "store_name", "nombre_sucursal", "name"],
    "shop_city": ["city", "shop_city", "store_city"],
    "shop_region": ["region", "state", "shop_region", "store_region"],
    "shop_country": ["country", "shop_country", "store_country"],
    "shop_channel": ["channel", "sales_channel", "shop_channel", "store_channel"],
}


def _find_column(df: pd.DataFrame, candidates: list[str]) -> str | None:
    normalized_columns = {column.lower(): column for column in df.columns}
    for candidate in candidates:
        if candidate.lower() in normalized_columns:
            return normalized_columns[candidate.lower()]
    return None


def _require_column(df: pd.DataFrame, logical_name: str, candidates: list[str], table_name: str) -> str:
    column = _find_column(df, candidates)
    if column is None:
        expected = ", ".join(candidates)
        raise ValueError(
            f"Cannot build comercial: table '{table_name}' is missing '{logical_name}'. "
            f"Expected one of: {expected}"
        )
    return column


def _series_or_na(df: pd.DataFrame, candidates: list[str]) -> pd.Series:
    column = _find_column(df, candidates)
    if column is None:
        return pd.Series(pd.NA, index=df.index)
    return df[column]


def _as_string(series: pd.Series) -> pd.Series:
    return series.astype("string").str.strip()


def _as_numeric(series: pd.Series) -> pd.Series:
    return pd.to_numeric(series, errors="coerce")


def _build_sales(sales: pd.DataFrame) -> pd.DataFrame:
    customer_key = _require_column(sales, "customer_id", SALES_COLUMNS["customer_id"], "sales")
    product_key = _require_column(sales, "product_id", SALES_COLUMNS["product_id"], "sales")
    shop_key = _require_column(sales, "shop_id", SALES_COLUMNS["shop_id"], "sales")

    comercial = pd.DataFrame(index=sales.index)
    comercial["sale_id"] = _as_string(_series_or_na(sales, SALES_COLUMNS["sale_id"]))
    comercial["customer_id"] = _as_string(sales[customer_key])
    comercial["product_id"] = _as_string(sales[product_key])
    comercial["shop_id"] = _as_string(sales[shop_key])

    sale_date = pd.to_datetime(_series_or_na(sales, SALES_COLUMNS["sale_date"]), errors="coerce")
    comercial["sale_date"] = sale_date.dt.normalize()
    comercial["sale_year"] = sale_date.dt.year.astype("Int64")
    comercial["sale_month"] = sale_date.dt.month.astype("Int64")
    comercial["sale_year_month"] = sale_date.dt.to_period("M").astype("string")

    comercial["sale_quantity"] = _as_numeric(_series_or_na(sales, SALES_COLUMNS["sale_quantity"]))
    comercial["sale_unit_price"] = _as_numeric(_series_or_na(sales, SALES_COLUMNS["sale_unit_price"]))
    comercial["sale_discount_amount"] = _as_numeric(
        _series_or_na(sales, SALES_COLUMNS["sale_discount_amount"])
    ).fillna(0)
    comercial["sale_total_amount"] = _as_numeric(_series_or_na(sales, SALES_COLUMNS["sale_total_amount"]))

    calculated_total = (
        comercial["sale_quantity"] * comercial["sale_unit_price"] - comercial["sale_discount_amount"]
    )
    comercial["sale_total_amount"] = comercial["sale_total_amount"].fillna(calculated_total)
    comercial["sale_status"] = _as_string(_series_or_na(sales, SALES_COLUMNS["sale_status"]))

    for trace_column in TRACE_COLUMNS:
        if trace_column in sales.columns:
            comercial[f"sale_{trace_column.removeprefix('__')}"] = sales[trace_column]

    return comercial


def _build_dimension(df: pd.DataFrame, table_name: str, column_map: dict[str, list[str]]) -> pd.DataFrame:
    key_name = next(iter(column_map))
    key_column = _require_column(df, key_name, column_map[key_name], table_name)

    dimension = pd.DataFrame(index=df.index)
    dimension[key_name] = _as_string(df[key_column])

    for output_column, candidates in column_map.items():
        if output_column == key_name:
            continue
        dimension[output_column] = _series_or_na(df, candidates)
        if output_column.endswith("_cost") or output_column.endswith("_price"):
            dimension[output_column] = _as_numeric(dimension[output_column])
        else:
            dimension[output_column] = _as_string(dimension[output_column])

    dimension = dimension.dropna(subset=[key_name])
    duplicate_count = dimension.duplicated(subset=[key_name]).sum()
    if duplicate_count:
        logger.warning(
            "Dimension '%s' has %s duplicated keys. Keeping the first record per key.",
            table_name,
            duplicate_count,
        )
    return dimension.drop_duplicates(subset=[key_name], keep="first")


def build_comercial_dataset(datasets: dict[str, pd.DataFrame]) -> pd.DataFrame:
    required_tables = {"customers", "products", "sales", "shops"}
    missing_tables = required_tables - set(datasets)
    if missing_tables:
        missing = ", ".join(sorted(missing_tables))
        raise ValueError(f"Cannot build comercial: missing input tables: {missing}")

    comercial = _build_sales(datasets["sales"])
    customers = _build_dimension(datasets["customers"], "customers", CUSTOMER_COLUMNS)
    products = _build_dimension(datasets["products"], "products", PRODUCT_COLUMNS)
    shops = _build_dimension(datasets["shops"], "shops", SHOP_COLUMNS)

    comercial = comercial.merge(customers, on="customer_id", how="left", validate="many_to_one")
    comercial = comercial.merge(products, on="product_id", how="left", validate="many_to_one")
    comercial = comercial.merge(shops, on="shop_id", how="left", validate="many_to_one")

    comercial["has_customer_match"] = comercial["customer_name"].notna()
    comercial["has_product_match"] = comercial["product_name"].notna()
    comercial["has_shop_match"] = comercial["shop_name"].notna()

    logger.info(
        "Built comercial dataset: %s rows, %s columns",
        len(comercial),
        len(comercial.columns),
    )
    return comercial
