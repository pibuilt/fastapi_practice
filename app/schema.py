from pydantic import BaseModel, Field  # Import BaseModel and Field from Pydantic for data validation and serialization
from pydantic import EmailStr  # Import EmailStr from Pydantic for validating email addresses
from datetime import datetime  # Import datetime for timestamp fields
from typing import Optional  # Import Optional for optional fields in Pydantic models

# User schemas defined first since they're referenced by Post schemas
class CreateUser(BaseModel):
    email: EmailStr  # Email field is required and must be a string
    password: str  # Password field is required and must be a string (no length limit, will be pre-hashed with SHA-256)

class UserOut(BaseModel):
    id: int  # ID field returned from database
    email: EmailStr  # Email field is required and must be a string
    timestamp: datetime  # Timestamp field returned as datetime object from database

    class Config:
        from_attributes = True  # Allows Pydantic to work with SQLAlchemy models (was orm_mode in Pydantic v1)

# Pydantic model for Post
# This class defines the structure and validation rules for a post object
class Post(BaseModel):
    title: str  # Title field is required and must be a string
    content: str  # Content field is required and must be a string
    published: bool = True  # Published field is optional with a default value of True, indicating the post is published by default


class CreatePost(Post):
    pass  # This class inherits from Post and can be used for creating new posts, it doesn't add any new fields but can be extended in the future if needed

class ResponsePost(Post):
    id: int  # ID field returned from database
    owner_id: int  # Owner ID field - foreign key to users table
    timestamp: datetime  # Timestamp field returned as datetime object from database
    owner: UserOut  # Owner details - nested user object showing who created the post
    
    class Config:
        from_attributes = True  # Allows Pydantic to work with SQLAlchemy models (was orm_mode in Pydantic v1)

class PostWithVotes(BaseModel):
    Post: ResponsePost  # The post object with all its details
    votes: int  # The number of votes (upvotes) this post has received
    
    class Config:
        from_attributes = True  # Allows Pydantic to work with SQLAlchemy models and tuples


class UserLogin(BaseModel):
    email: EmailStr  # Email field is required and must be a string
    password: str  # Password field is required and must be a string (no length limit, will be pre-hashed with SHA-256)

class Token(BaseModel):
    token: str  # Token field is required and must be a string
    token_type: str  # Token type field is required and must be a string (e.g., "bearer")

class TokenData(BaseModel):
    user_id: Optional[int]  # User ID field is required and must be an integer, used for storing user ID in token data


class Vote(BaseModel):
    post_id: int  # Post ID field is required and must be an integer, used to identify which post the vote is for
    dir: int = Field(..., ge=0, le=1)  # Direction field is required and must be an integer (0 or 1), where 1 indicates an upvote and 0 indicates removing an upvote



class PostOut(BaseModel):
    Post: ResponsePost  # The post object with all its details including owner info
    votes: int  # Number of votes this post has received
    
    class Config:
        from_attributes = True  # Allows Pydantic to work with SQLAlchemy models and tuples
