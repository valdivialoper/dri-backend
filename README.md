# GAPID API

> RESTful API de la Plataforma para la Gestión Administrativa de Programas y Proyectos de I + D.

## Índice

1. [Instalación del ambiente](#1-instalación-del-ambiente)
    - [Requisitos](#requisitos)
    - [Imágenes de docker](#imágenes-de-docker)
    - [Instalación de las dependencias](#11-instalación-de-las-dependencias)
    - [Variables de entorno](#12-variables-de-entorno)
    - [Base de datos y trampa de correo](#13-base-de-datos-y-trampa-de-correo)
    - [Aplicar migraciones](#14-aplicar-migraciones)
    - [Correr el servidor de desarrollo de Django](#15-correr-el-servidor-de-desarrollo-de-django)

2. [Cargar base de datos de prueba](#2-cargar-base-de-datos-de-prueba)
    - [Buscar el id del contenedor de PostgreSQL](#21-buscar-el-id-del-contenedor-de-postgresql)
    - [Copiar el dump file en la raíz del contenedor](#22-copiar-el-dump-file-en-la-raíz-del-contenedor)
    - [Ejecutar una shell en el contenedor](#23-ejecutar-una-shell-en-el-contenedor)
    - [Ejecutar un comando psql para restaurar la base de datos](#24-ejecutar-un-comando-psql-para-restaurar-la-base-de-datos)

## 1. Instalación del ambiente

### Requisitos

* [Python (v11)](https://www.python.org/downloads/release/python-3117/)
* [Docker](https://www.docker.com/get-started/)

### Imágenes de docker

* backend-pdf_generation 
* postgres
* minio/mc 
* dpage/pgadmin4
* minio/minio 
* elasticsearch
* redis 
* mailhog/mailhog

## 1.1 Instalación de las dependencias

Cree el .venv y ejecute el siguiente comando:

```commandline
pip install -r requirements.txt
```

## 1.2. Variables de entorno

Crea un archivo `.env` en la raiz del proyecto y añade las siguientes variables de entorno:

```
# API
API_BASE_URL=http://localhost:8000
DJANGO_SECRET_KEY=1234
DJANGO_DEBUG=False
DJANGO_SUPERUSER_USERNAME=admin
DJANGO_SUPERUSER_PASSWORD=admin
DJANGO_SUPERUSER_EMAIL=dri@dri.com
SECRET_KEY='pSwnqT3nOqG0G5lhEFpkLFy9aF2rFgBh1X_o5KQWqkE'
DJANGO_ALLOWED_HOSTS=*
CSRF_TRUSTED_ORIGINS=http://localhost:8000
CORS_ALLOWED_ORIGINS=http://localhost:8000

DATABASE_URL=postgres://postgres:postgres@localhost:5432/dri
DATABASE_HOST=localhost
DATABASE_PORT=5433
DATABASE_NAME=dri
DATABASE_USER=postgres
DATABASE_PASSWORD=postgres

REDIS_HOST=localhost
REDIS_PORT=6379
REDIS_DATABASES=16

EMAIL_HOST=localhost
EMAIL_HOST_USER=dri
EMAIL_HOST_PASSWORD=dri
EMAIL_PORT=1025

WEB_APP_BASE_URL=http://localhost:3000
WEB_APP_REGISTER_URL=http:/registrar
WEB_APP_PASSWORD_RESET_URL=http:/restablecer-contrasena/confirmar
WEB_APP_LOGIN_URL=http:/autenticar
WEB_APP_PROJECT_SHEET_URL=/?token={}

# API DB
POSTGRES_DB=${DATABASE_NAME}
POSTGRES_USER=${DATABASE_USER}
POSTGRES_PASSWORD=${DATABASE_PASSWORD}

# Keycloak (IDP)
KEYCLOAK_POSTGRES_USER=postgres
KEYCLOAK_POSTGRES_PASSWORD=postgres
KEYCLOAK_POSTGRES_DB_PORT=5434

KEYCLOAK_SERVER_URL="http://localhost:8080/auth"
KEYCLOAK_REALM_NAME="master"
KEYCLOAK_CLIENT_ID="dri-api"
KEYCLOAK_CLIENT_SECRET_KEY="ryyXfZ8lyegh4gdZ2kfbk0bCLLY29y8F"

# Elasticsearch
ELASTIC_PASSWORD=changeme
ELASTICSEARCH_HOST=localhost
ELASTICSEARCH_PORT=9200

# Media storage config (MINIO)
AWS_ACCESS_KEY_ID=dri
AWS_SECRET_ACCESS_KEY=my-super-secret-access-key
AWS_STORAGE_BUCKET_NAME=spp
AWS_ACCESS_PORT=9000
AWS_INTERFACE_PORT=9001
AWS_S3_ENDPOINT_URL='http://127.0.0.1:9000/'
MINIO_ENDPOINT='localhost:9000'

#Encrypt information
ENCRYPTION_KEY=b'pSwnqT3nOqG0G5lhEFpkLFy9aF2rFgBh1X_o5KQWqkE'
PDF_GENERATOR_URL="http://localhost:8001/api/generate"
```

## 1.3 Contenedores de docker

```commandline
docker compose -f compose.dev_env.yaml up -d
```


## 1.4 Aplicar migraciones

Ejecutar el siguiente comando:

```commandline
python3 manage.py migrate
```

## 1.5 Correr el servidor de desarrollo de Django

Ejecutar el siguiente comando:

```commandline
python3 manage.py runserver
```

## Comandos disponibles

### Crear *superuser*

```commandline
python3 manage.py createsuperuser
```

### Generar migraciones

```commandline
python3 manage.py makemigrations
```

### Aplicar migraciones

```commandline
python3 manage.py migrate
```

### Vaciar y reiniciar la base de datos

> Alerta!

```commandline
python3 manage.py reset_db
```

## 2. Cargar base de datos de prueba

### 2.1 Buscar el id del contenedor de PostgreSQL

Para buscar el id del contenedor listamos aquellos en ejecución, utiliza el siguiente comando:

```shell
docker ps
```

El resultado será similar a la siguiente tabla:

| CONTAINER ID | IMAGE             | COMMAND               | CREATED          | STATUS         | PORTS                                            | NAMES            |
|--------------|-------------------|-----------------------|------------------|----------------|--------------------------------------------------|------------------|
| 67d6ea49805b | dpage/pgadmin4    | "/entrypoint.sh"      | 20 minutes ago  | Up 13 minutes | 443/tcp, 0.0.0.0:5050->80/tcp                    | dri-dev-pgadmin |
| 3439b33941df | mailhog/mailhog   | "MailHog"             | 32 hours ago    | Up 14 minutes | 0.0.0.0:1025->1025/tcp, 0.0.0.0:8025->8025/tcp   | dri_dev_mailhog |
| ebd15eb6085e | postgres:14-alpine| "docker-entrypoint.s…"| 32 hours ago    | Up 14 minutes | 5432/tcp, 0.0.0.0:5432->5432/tcp                 | dri_dev_db     |


El id del contenedor es:
```
ebd15eb6085e
```

### 2.2 Copiar el dump file en la raíz del contenedor

Para copiar el archivo dump en la raíz del contenedor, utiliza el siguiente comando, reemplazando `<DIR_FILE>` con la ruta del archivo y `<CONTAINER ID>` con el ID del contenedor:

```
docker cp <DIR_FILE> <CONTAINER ID>:/
```

Ejemplo:

```
docker cp D:\\development_cesim-2024_05_10_12_00_04-dump.sql ebd15eb6085e:/
```

### 2.3 Ejecutar una shell en el contenedor

Para ejecutar una shell en el contenedor, utiliza el siguiente comando, reemplazando `<CONTAINER ID>` con el ID del contenedor:

```
docker exec -it <CONTAINER ID> bash
```

Ejemplo:

```
docker exec -it ebd15eb6085e bash
```

### 2.4 Ejecutar un comando psql para restaurar la base de datos

Para restaurar la base de datos utilizando psql, utiliza el siguiente comando, reemplazando `<FILE>` con el nombre del archivo dump:

```
psql -U postgres -d dri -f <FILE>
```

Ejemplo:

```
psql -U postgres -d dri -f development_cesim-2024_05_10_12_00_04-dump.sql
```

Al correr el comando apareceran unas lineas en consola con las operaciones aplicadas. Espera a que concluya la operación. Debe observarse algo así:

````
SET
SET
SET
SET
SET
 set_config
------------

(1 row)

SET
SET
SET
SET
ALTER TABLE
ALTER TABLE
ALTER TABLE
ALTER TABLE
ALTER TABLE
ALTER TABLE
...
--------
     13
(1 row)

 setval
....
````
