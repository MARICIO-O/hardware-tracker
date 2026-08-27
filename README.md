Hardware Tracker

Una API REST para administrar componentes de PC y armar builds.

Con  este proyecto podes:

°Agregar, modificar y eliminar componente.
°Crear build de PC.
°Evitar tener dos componente de la misma categoria en un build.
°Ver el precio total de una build.

Tecnologias

°FastAPI--- para crear la API.
°SQLModel --- para trabajar con la base de datos.
°PostgreSQL --- base de datos.
°Docker --- para ejecutar PostgreSQL.
°python-dotenv --- para manejar la variable de entorno.
°pytest --- para los test.

Requisitos

antes de empezar necesitas tener instalado:

°Python 3.10 o superior
°Docker Desktop.

Como ejecutarlo

1. Clonar el proyecto
git clone https://github.com/MARICIO-O/hardware-tracker.git cd hardware-tracker

2. Crear el entorno virtual
python -m venv venv

En window:venv/Scripts/activate

3. instalar las dependencias
pip install -r requirements.txt

4. Crear la base de datos
Ejecuta este comando para levantar PostgreSQL con Docker:
docker run --name hardware-tracker-db -e POSTGRES_PASSWORD=devpassword -e POSTGRES_DB=hardware_tracker -p 5432:5432 -d postgres

5. Configurar las variables de entorno
Crear un archivo .env en la carpeta principal del proyecto:

DATABASE_URL=postgresql://postgres:devpassword@localhost:5432/hardware_tracker

6. iniciar la API
unicorn main:app --reload

Una vez iniciada, podes abrir:
http://127.0.0.1:8000/docs

Ahi vas a encontrar la documentacion de Swagger y poder probar los endpoints directamente desde el navegador.

Tests
Para ejecutar los tests:
pytest

Endpoints

Componente

Metodo   |  Ruta              | Que hace

GET      | /componentes       | Lista todos los componentes
POST     | /componentes       | Crea un componente
GET      | /componentes/{id}  | Busca un component
PUT      | /componentes/{id}  | Modifica un componente
DELETE   | /componentes/{id}  | Elimina un componente

Builds

Metodos  | Rutas                                            |Que hace

GET      | /builds                                          | Lista de todas de
                                                              todas las builds

POST     | /builds                                          |Crea una build

POST     | /builds/{build_id}/componentes/{componentes_id}  | Agrega un
                                                              componente a una build
DELETE   | /builds/{build_id}/componentes/{componentes_id}  | Quita un componente
                                                              de una build
GET      | /builds/{build_id}/detalle                       | Muestra una build
                                                              con sus componentes
GET      | /builds/{build_id}/precio_total                  | calcula el precio
                                                              total de una build


Sobre el proyecto
Este proyecto fue hecho para practivar el desarrollo de APIs con FastAPi, el manejo de bases de datos con PostgreSQL/SQLModel y la creacion de tests automatizados con pytest.