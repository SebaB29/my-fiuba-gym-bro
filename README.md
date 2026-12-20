# 🏋️‍♂️ MyFiubaGymBro

**MyFiubaGymBro** is a web platform developed as a project for FIUBA. It helps students stay in shape and keep track of their habits. It has a **FastAPI** backend, a **React + TypeScript** frontend and a **PostgreSQL** database, all run with Docker Compose.

## 📦 Core Technologies
* 🐍 **Python** + **FastAPI** + **SQLAlchemy**
* 🐘 **PostgreSQL** + **Alembic** (migrations)
* ⚛️ **React** + **TypeScript** + **Vite**
* 🐳 **Docker** + **Docker Compose**

## 🧱 Project Structure
```text
.
├── backend/        # FastAPI source code, migrations and tests
├── frontend/       # React + Vite source code
├── local-running/  # docker-compose.yml and environment example
└── README.md
```

## 🚀 Running the project

Requirements: Docker and Docker Compose.

```bash
cd local-running
docker compose up --build   # starts the database, the API and the frontend
docker compose down         # stops everything
```

* Frontend: http://localhost:8080
* API and docs: http://localhost:8000/docs

Use `--build` whenever the code changes, because the images copy the source at build time.

**Note:** the database has no persistent volume yet, so `docker compose down` deletes its data.

### ⚙️ Configuration
Every variable has a default, so the project runs without a `.env` file. To change them, copy `local-running/.env.example` to `local-running/.env`.

| Variable | Used by | Default |
|----------|---------|---------|
| `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_DB` | database and backend | `postgres`, `secret`, `myfiubagymbro` |
| `VITE_API_URL` | frontend (built into the image) | `http://localhost:8000/api` |
| `CORS_ORIGINS` | backend (comma-separated) | `*` |

## 🛠️ Development without Docker

Backend (from `backend/`), with a PostgreSQL database reachable through `DB_URL` (see `backend/.env.example`):
```bash
pip install -r requirements.txt
alembic upgrade head
fastapi run src/main.py --port 8000
```

Frontend (from `frontend/`):
```bash
npm install
npm run dev
```

### 🧪 Tests
Run `pytest` from `backend/`. Unit tests need no database. Integration tests run only when `TEST_DB_URL` points to an empty, disposable PostgreSQL database:
```bash
TEST_DB_URL=postgresql+psycopg2://postgres:secret@localhost:5432/myfiubagymbro_test pytest
```

### 🗄️ Changing the database schema
Schema changes go through Alembic. Do not edit tables by hand.
1. Change the model in `backend/src/repositories/models/`.
2. From `backend/`, generate a revision: `alembic revision --autogenerate -m "short description"`.
3. Review the generated file in `backend/alembic/versions/`. The app applies pending migrations at startup.
4. Run `alembic check` to confirm the models and migrations agree.

## 🤝 Contributing
1. Fork the project.
2. Create your feature branch (`git checkout -b feature/AmazingFeature`).
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`).
4. Push to the branch (`git push origin feature/AmazingFeature`).
5. Open a Pull Request.

## 👥 Team

| Nombre                | Usuario de GitHub                                       |
|-----------------------|---------------------------------------------------------|
| Sebastián Brizuela    | [@SebaB29](https://github.com/SebaB29)                  |
| Federico Solari       | [@FedericoSolari](https://github.com/FedericoSolari)    |
| Luciano Gamberale     | [@lucianogamberale](https://github.com/lucianogamberale)|
| Joaquín Velurtas      | [@joaquinvelurtas](https://github.com/joaquinvelurtas)  |
| Santiago Rocco        | [@SantiagoRocco](https://github.com/SantiagoRocco)      |

## 📄 License
This project is licensed under the MIT License - see the LICENSE file for details.
