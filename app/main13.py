# CRUD - Create, Read, Update, Delete
# This is the main application file that sets up FastAPI and includes routers
# This file serves as the entry point for the FastAPI application, organizing routes through routers
from fastapi import FastAPI  # Import FastAPI to create the main application instance
from . import models  # Import models to access database table definitions
from .database import engine  # Import the SQLAlchemy engine for database connection
from .routers import post, user, auth, votes  # Import the post, user, auth, and votes routers that contain our API endpoints
from fastapi.middleware.cors import CORSMiddleware  # Import CORS middleware to handle cross-origin requests

# Create an instance of FastAPI
# This is the main application object that will handle all HTTP requests
app = FastAPI()

# Add CORS middleware
# This allows the API to be accessed from different origins (e.g., a frontend application running on a different port)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://www.google.com"],  # Allow requests from any origin
    allow_credentials=True,  # Allow sending credentials (e.g., cookies)
    allow_methods=["*"],  # Allow all HTTP methods
    allow_headers=["*"]  # Allow all headers
)

# Create all database tables
# This line automatically creates all tables defined in the models.py file in the database
# It checks if tables exist and creates them if they don't, based on the SQLAlchemy models
models.Base.metadata.create_all(bind=engine)

# Include routers
# The include_router method registers all routes from a router with the main app
# The prefix and tags are defined in the individual router files (post.py and user.py)
# so we just include them without needing to specify prefix or tags here
app.include_router(post.router)
app.include_router(user.router)
app.include_router(auth.router)
app.include_router(votes.router)

# Root endpoint
# This is a simple health check or welcome endpoint at the base URL "/"
# It's not part of any router and is defined directly on the main app
@app.get("/")  # Decorator that defines a GET endpoint at the root path "/"
async def root():  # Async function to handle requests to the root endpoint
    return {"message": "Welcome to Posts API"}  # Returns a welcome message as JSON
