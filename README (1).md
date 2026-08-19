# Items API — REST API Development

A CRUD REST API built with **FastAPI**, secured with **JWT authentication**,
using Pydantic for input validation and returning consistent error responses.

## Features
- User registration & login (`/auth/register`, `/auth/login`)
- Passwords hashed with PBKDF2-HMAC-SHA256 (salted, stdlib `hashlib`)
- JWT access tokens (via `python-jose`), required on all `/items` routes
- Full CRUD on `items`: create, list, get, update, delete
- Request validation via Pydantic models (`schemas.py`) — invalid input returns `422`
  with a structured error body
- Consistent error handling for 400 / 401 / 404 responses
- Auto-generated interactive docs at `/docs` (Swagger UI) and `/redoc`

## Project structure
```
rest_api/
├── main.py          # FastAPI app & route definitions
├── schemas.py        # Pydantic request/response models
├── database.py        # In-memory data store + password hashing
├── auth.py           # JWT creation & verification
├── requirements.txt
└── README.md
```

## Setup
```bash
cd rest_api
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

## Running it
```bash
uvicorn main:app --reload
```
Then open http://127.0.0.1:8000/docs for interactive Swagger docs.

## Example usage (curl)

**Register:**
```bash
curl -X POST http://127.0.0.1:8000/auth/register \
  -H "Content-Type: application/json" \
  -d '{"username": "asha", "password": "secret123"}'
```

**Login (get a token):**
```bash
curl -X POST http://127.0.0.1:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username": "asha", "password": "secret123"}'
```

**Create an item (authenticated):**
```bash
curl -X POST http://127.0.0.1:8000/items \
  -H "Authorization: Bearer <your_token>" \
  -H "Content-Type: application/json" \
  -d '{"name": "Notebook", "price": 4.99, "quantity": 100}'
```

## Notes on the data layer
`database.py` uses in-memory Python dicts so the project runs with zero external
services. Because routes only call functions from that module, swapping in a real
database (SQLite/Postgres via SQLAlchemy) later means changing `database.py`
only — `main.py` doesn't change.

## Deliverable checklist (per task brief)
- [x] Public GitHub repository
- [x] Source code
- [x] API documentation (auto-generated `/docs`, plus this README)
- [ ] Postman collection — export one from the running `/docs` OpenAPI schema
- [x] README documentation
