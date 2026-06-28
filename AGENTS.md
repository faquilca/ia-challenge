# AGENTS.md

Guia de contexto para trabajar en el workspace `ia-challenge`.

## Proyecto

Este repositorio implementa un flujo de ingesta, transformacion y visualizacion de datos comerciales.

El objetivo principal es extraer tablas operacionales desde MySQL, construir un dataset analitico llamado `comercial` en formato Parquet y generar un dashboard HTML con metricas de ventas.

El dashboard final se encuentra en `index.html` y consume datos agregados derivados de `data/processed/comercial.parquet`.

## Estructura

- `README.md`: documentacion principal del proyecto, flujo realizado, tablas de origen, dataset comercial y salidas generadas.
- `src/main.py`: punto de entrada del pipeline de ingesta, transformacion y escritura del dataset final.
- `src/ingestion/`: modulos de extraccion de tablas desde MySQL y persistencia raw en Parquet.
- `src/transformation/build_comercial_dataset.py`: logica para construir el dataset analitico `comercial`.
- `src/output/write_parquet.py`: utilidad para escribir DataFrames en formato Parquet.
- `sql/`: consultas SQL usadas para extraer `customers`, `products`, `sales` y `shops`.
- `config/settings.yaml`: configuracion de rutas, tablas, salidas y parametros de ingesta.
- `.env.example`: plantilla de variables de entorno para la conexion a MySQL.
- `data/raw/`: salida local de tablas extraidas en formato Parquet, si la ingesta raw esta habilitada.
- `data/processed/comercial.parquet`: dataset analitico final.
- `index.html`: dashboard HTML generado con KPI y graficos comerciales.

## Flujo de Trabajo

- Primero revisar `README.md` para entender el objetivo, salidas y ejecucion esperada.
- Luego inspeccionar la estructura del repositorio con `rg --files` o el explorador de archivos.
- Revisar dependencias en `requirements.txt` antes de ejecutar scripts.
- Verificar configuracion en `config/settings.yaml` y credenciales esperadas en `.env.example`.
- Antes de modificar transformaciones, revisar columnas reales de las tablas raw o del dataset `comercial`.
- Validar cambios antes de cerrar la tarea, idealmente ejecutando el pipeline o una comprobacion puntual del archivo afectado.

## Comandos Utiles

Instalar dependencias:

```bash
pip install -r requirements.txt
```

Ejecutar el pipeline completo:

```bash
python -m src.main
```

Listar archivos del proyecto:

```bash
rg --files
```

Inspeccionar columnas del dataset comercial:

```bash
python -c "import pandas as pd; df = pd.read_parquet('data/processed/comercial.parquet'); print(df.columns.tolist())"
```

Ver estado de cambios:

```bash
git status --short
```

## Reglas

- No borrar archivos sin justificar el motivo y revisar su impacto.
- Evitar cambios grandes o refactors amplios sin explicar el alcance.
- Respetar rutas de datos, scripts criticos y configuraciones existentes.
- No versionar credenciales reales ni modificar `.env` con secretos.
- Mantener `data/processed/comercial.parquet` como salida analitica principal.
- Si se cambian alias de columnas o joins, validar que el dataset `comercial` siga construyendose correctamente.
- Si se modifica `index.html`, verificar que sigan existiendo el KPI, la tendencia diaria, el pastel por tienda y las barras por producto.

## Riesgos

- Dependencias faltantes o versiones distintas a `requirements.txt`.
- Datos Parquet no versionados o generados localmente en `data/raw/` y `data/processed/`.
- Conectividad externa a MySQL bloqueada por permisos, firewall o sandbox.
- Credenciales incompletas o ausentes en variables de entorno.
- Diferencias entre nombres esperados de columnas y nombres reales en la base.
- Pasos manuales de ejecucion, como instalar dependencias, crear `.env` o habilitar acceso de red.
- `index.html` usa Chart.js desde CDN; requiere conexion a internet para renderizar graficos si la libreria no esta cacheada.
