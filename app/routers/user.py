from fastapi import APIRouter, HTTPException, status, Depends  # Import necessary FastAPI components
from sqlalchemy.orm import Session  # Import Session for database session management
from .. import models, schema, utils  # Import database models, Pydantic schemas, and utility functions
from ..database import get_db  # Import the database session dependency

# Create an APIRouter instance
# This router will handle all user-related endpoints
# The prefix="/users" means all routes defined in this router will be prefixed with /users
# So: @router.post("/") becomes /users/ (for creating a new user)
#     @router.get("/{id}") becomes /users/{id} (for getting a user by ID)
router = APIRouter(
    prefix="/users",
    tags=["Users"]
)

@router.post("/", status_code=status.HTTP_201_CREATED, response_model=schema.UserOut)  # POST endpoint at /users/ to create a new user, returns 201 status code
def create_user(user: schema.CreateUser, db: Session = Depends(get_db)):  # Accepts user data from request body and database session
    
    hashed_password = utils.hash_password(user.password)  # Use the custom hash_password function that handles long passwords
    new_user = models.User(email=user.email, password=hashed_password)
    db.add(new_user)
    db.commit()
    db.refresh(new_user)  # Refresh the object to get the generated ID and timestamp from the database
    return new_user  # Return the newly created user (response_model will format it according to UserOut schema)

@router.get("/{id}", response_model=schema.UserOut)  # GET endpoint at /users/{id} to retrieve a user by their ID
def get_user(id: int, db: Session = Depends(get_db)):  # Accepts user ID from URL path parameter and database session
    user = db.query(models.User).filter(models.User.id == id).first()  # Query the database for a user with the given ID
    if not user:  # If no user is found with the given ID, raise a 404 Not Found exception
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail=f"User with id {id} was not found")
    return user  # Return the retrieved user as JSON
