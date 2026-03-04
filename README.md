# Main13 - Organized FastAPI Application

This folder is a reorganized version of `main12`, with all application code moved into an `app/` package for cleaner structure.

## Folder Structure

```
main13/
├── app/                        # Application package
│   ├── __init__.py
│   ├── main.py                 # FastAPI app entry point
│   ├── database.py             # Database connection & session
│   ├── models.py               # SQLAlchemy ORM models
│   ├── schema.py               # Pydantic request/response schemas
│   ├── oauth.py                # JWT token creation & verification
│   ├── utils.py                # Utility functions (password hashing)
│   └── routers/                # Route handlers
│       ├── __init__.py
│       ├── auth.py             # Login endpoint
│       ├── post.py             # Post CRUD endpoints
│       ├── user.py             # User registration & retrieval
│       └── votes.py            # Vote endpoints
├── alembic/                    # Database migrations
│   ├── env.py
│   ├── script.py.mako
│   └── versions/
├── alembic.ini                 # Alembic configuration
├── requirements.txt
└── .env.example                # Environment variable template
```

## To Run

From the `main13/` directory:

```bash
fastapi dev app/main.py
```

Or with uvicorn:

```bash
uvicorn app.main:app --reload
```

## Environment Variables

Copy `.env.example` to `.env` and fill in your values:

```bash
copy .env.example .env
```

## Key Features

- User registration with bcrypt password hashing
- JWT token-based authentication
- Protected post CRUD endpoints
- Vote system (upvote/remove upvote)
- CORS middleware
- Alembic database migrations
