# FastAPI Rentacar

API de catálogo de autos usando FastAPI, SQLAlchemy y PostgreSQL en contenedor (Podman).

## Ejecutar

1. Levantar PostgreSQL:

   ```bash
   podman run -d \
     --name postgres_autos \
     -e POSTGRES_USER=adm \
     -e POSTGRES_PASSWORD=XXXXXX \
     -e POSTGRES_DB=autos_db \
     -p 5432:5432 \
     -v autos_db_data:/var/lib/postgresql/data \
     postgres:16-alpine
   ```

2. Instalar dependencias:

   ```bash
   pip install -r requirements.txt
   ```

3. Ejecutar la API:

   ```bash
   python app_db.py
   ```

4. Probar en `http://localhost:8000/docs`.
