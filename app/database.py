from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import os
from dotenv import load_dotenv

load_dotenv()  # Load environment variables from .env file

SQLALCHEMY_DATABASE_URL = os.getenv("DATABASE_URL")

engine = create_engine(SQLALCHEMY_DATABASE_URL) #, connect_args={"check_same_thread": False} for SQLite
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine) # Create a session factory that will be used to create database sessions. autocommit=False means that changes to the database will not be automatically committed, and 
#autoflush=False means that changes will not be automatically flushed to the database before queries are executed. 
#bind=engine tells SQLAlchemy to use the specified engine for database connections.

Base = declarative_base() # Create a base class for our database models. This is used to define the structure of our database tables and to create the tables in the database.

def get_db():
    db = SessionLocal()  # Create a new database session using the session factory defined in the database module
    try:
        yield db  # Yield the database session to be used in API endpoints. This allows for dependency injection in FastAPI.
    finally:
        db.close()  # Ensure that the database session is closed after use to free up resources
