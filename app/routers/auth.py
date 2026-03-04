from fastapi import APIRouter, Depends, HTTPException, status, Response  # Import necessary FastAPI components for routing and error handling
from sqlalchemy.orm import Session  # Import Session for database interactions
from .. import database, schema, models, utils, oauth  # Import database connection, Pydantic schemas, and user model for authentication
from fastapi.security.oauth2 import OAuth2PasswordRequestForm  # Import OAuth2PasswordRequestForm for handling login form data

router = APIRouter(tags=["Authentication"])  # Create a new APIRouter instance for authentication-related routes, tagged as "Authentication"

@router.post("/login", response_model=schema.Token)  # Define a POST endpoint for user login at the path "/login"
async def login(user_credentials: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(database.get_db)):  # Async function to handle login requests, with database session dependency
    user = db.query(models.User).filter(models.User.email == user_credentials.username).first()  # Query the database for a user with the given email
    if not user:  # If no user is found with the provided email
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid email or password")  # Raise a 401 Unauthorized error if the user is not found

    if not utils.verify_password(user_credentials.password, user.password):  # Verify the provided password against the stored hashed password
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid email or password")  # Raise a 401 Unauthorized error if the password is incorrect

    #Create token
    #return token
    token = oauth.create_access_token(data={"user_id": user.id})
    return schema.Token(token=token, token_type="bearer")  # Return the generated token (replace with actual token generation in production)
