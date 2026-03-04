from jose import JWTError, jwt  # Import JWTError for handling JWT exceptions and jwt for encoding and decoding JWT tokens
from datetime import datetime, timedelta  # Import datetime and timedelta for handling token expiration times
from .schema import TokenData  # Import the TokenData Pydantic model for validating token data
#Secret key to encode and decode JWT tokens
from fastapi import Depends, HTTPException, status  # Import Depends for dependency injection, HTTPException for error handling, and status for HTTP status codes
from fastapi.security import OAuth2PasswordBearer  # Import OAuth2PasswordBearer for handling OAuth2 password flow
from . import database  # Import the database module for database interactions
from sqlalchemy.orm import Session  # Import Session for database interactions
from . import models  # Import the models module for database models
import os
from dotenv import load_dotenv

load_dotenv()  # Load environment variables from .env file

SECRET_KEY = os.getenv("SECRET_KEY")
ALGORITHM = os.getenv("ALGORITHM", "HS256")  # Define the algorithm used for encoding and decoding JWT tokens (HMAC with SHA-256 in this case)
#Expiration time for tokens (e.g., 30 minutes)
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "300"))  # Define the expiration time for access tokens in minutes (30 minutes in this case)

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")  # Define the OAuth2 password flow with the token URL set to "login" (this is the endpoint where clients will send their credentials to obtain a token)


def create_access_token(data: dict):
    to_encode = data.copy()  # Create a copy of the input data to encode in the JWT token
    # Here you would typically add an expiration time to the token payload
    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})  # Add the expiration time to the token payload
    
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)  # Encode the data into a JWT token using the secret key and specified algorithm
    return encoded_jwt  # Return the encoded JWT token


def verify_access_token(token: str, credentials_exception):
    
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])  # Decode the JWT token using the secret key and specified algorithm
        user_id: str = payload.get("user_id")  # Extract the user ID from the token payload
        if user_id is None:  # If the user ID is not found in the token payload
            raise credentials_exception  # Raise the provided credentials exception
        token_data = TokenData(user_id=user_id)  # Create a TokenData instance with the extracted user ID
    except JWTError:  # If there is an error decoding the token (e.g., invalid token, expired token)
        raise credentials_exception  # Raise the provided credentials exception
    
    return token_data  # Return the token data (which includes the user ID) if the token is valid

def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(database.get_db)):
    credentials_exception = HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Could not validate credentials", headers = {"WWW-Authenticate": "Bearer"})  # Define an HTTPException to raise if token validation fails, with a 401 status code and appropriate headers for authentication
    token_data = verify_access_token(token, credentials_exception)  # Verify the access token and return the token data (which includes the user ID) if valid, or raise an exception if invalid
    user = db.query(models.User).filter(models.User.id == token_data.user_id).first()  # Query the database for the user with the ID extracted from the token
    if not user:  # If no user is found with the extracted user ID
        raise credentials_exception  # Raise the credentials exception if no matching user is found
    return user  # Return the found user object if valid
