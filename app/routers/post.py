from fastapi import APIRouter, HTTPException, status, Depends  # Import necessary FastAPI components
from typing import List, Optional  # Import List for typing list responses and Optional for optional parameters
from sqlalchemy.orm import Session  # Import Session for database session management
from sqlalchemy import func  # Import func for SQL functions like count()
from .. import models, oauth, schema  # Import database models, oauth, and Pydantic schemas
from ..database import get_db  # Import the database session dependency

# Create an APIRouter instance
# This router will handle all post-related endpoints
# The prefix="/posts" means all routes defined in this router will be prefixed with /posts
# So: @router.get("/") becomes /posts/
#     @router.get("/{id}") becomes /posts/{id}
#     @router.get("/latest") becomes /posts/latest
router = APIRouter(
    prefix="/posts",
    tags=["Posts"]
)

# CREATE - Create a new post
@router.post("/", status_code=status.HTTP_201_CREATED, response_model=schema.PostOut)  # POST endpoint at /posts/ (due to prefix) to create a new post, returns 201 status code
def create_post(post: schema.CreatePost, db: Session = Depends(get_db), get_current_user: int = Depends(oauth.get_current_user)):  # Accepts post data from request body and database session
    print(get_current_user.email)  # Print the current user (for debugging purposes, can be removed in production)
    new_post = models.Post(owner_id=get_current_user.id, **post.dict())  # Create a new Post instance using the SQLAlchemy model, setting owner_id from current user
    db.add(new_post)  # Add the new post to the database session
    db.commit()  # Commit the transaction to save changes to the database
    db.refresh(new_post)  # Refresh the object to get the generated ID and other default values from the database
    
    # Get vote count for the new post (will be 0)
    result = db.query(models.Post, func.count(models.Vote.post_id).label("votes")).join(
        models.Vote, models.Vote.post_id == models.Post.id, isouter=True
    ).group_by(models.Post.id).filter(models.Post.id == new_post.id).first()
    
    # Return result - FastAPI will automatically format it as {"Post": {...}, "votes": ...}
    return result

# READ - Get all posts with vote counts
@router.get("/", response_model=List[schema.PostOut])  # GET endpoint at /posts/ (due to prefix) to retrieve all posts with vote counts
def get_posts(db: Session = Depends(get_db), get_current_user: int = Depends(oauth.get_current_user), limit: int = 10, skip: int = 0, search: Optional[str] = ""):  # Accepts database session as dependency, limit for pagination (default 10), skip for offset (default 0), and search for filtering posts by title (optional)
    # Query posts with vote counts using LEFT JOIN to include posts with 0 votes
    # Uses SQLAlchemy's func.count() to aggregate vote counts per post
    results = db.query(models.Post, func.count(models.Vote.post_id).label("votes")).join(
        models.Vote, models.Vote.post_id == models.Post.id, isouter=True
    ).group_by(models.Post.id).filter(
        models.Post.title.contains(search)
    ).limit(limit).offset(skip).all()
    
    # Format results to match PostOut schema with nested Post and votes
    return results


# READ - Get the latest posts with vote counts
# IMPORTANT: This endpoint must be defined BEFORE /{id} because FastAPI matches routes in order
# If /{id} came first, FastAPI would try to match "latest" as an id parameter
@router.get("/latest", response_model=List[schema.PostOut])  # GET endpoint at /posts/latest (due to prefix) to retrieve the most recent posts with vote counts
def get_latest_post(db: Session = Depends(get_db), get_current_user: int = Depends(oauth.get_current_user), limit: int = 10):  # Accepts database session as dependency
    # Query latest posts with vote counts
    latest_posts = db.query(models.Post, func.count(models.Vote.post_id).label("votes")).join(
        models.Vote, models.Vote.post_id == models.Post.id, isouter=True
    ).group_by(models.Post.id).order_by(models.Post.id.desc()).limit(limit).all()
    
    if not latest_posts:  # Check if there are no posts
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail="No posts available")
    
    # Format results to match PostOut schema with nested Post and votes
    return latest_posts


# READ - Get a single post by ID with vote count
@router.get("/{id}", response_model=schema.PostOut)  # GET endpoint at /posts/{id} (due to prefix) to retrieve a specific post by its ID with vote count
def get_post(id: int, db: Session = Depends(get_db), get_current_user: int = Depends(oauth.get_current_user)):  # Accepts post ID from URL path parameter and database session
    # Query the post with its vote count
    result = db.query(models.Post, func.count(models.Vote.post_id).label("votes")).join(
        models.Vote, models.Vote.post_id == models.Post.id, isouter=True
    ).group_by(models.Post.id).filter(models.Post.id == id).first()
    
    if not result:  # If no post is found with the given ID, raise a 404 Not Found exception
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail=f"Post with id {id} was not found")
    
    # Return result - FastAPI will automatically format it as {"Post": {...}, "votes": ...}
    return result


# UPDATE - Update a post by ID
@router.put("/{id}", response_model=schema.PostOut)  # PUT endpoint at /posts/{id} (due to prefix) to update an existing post by its ID
def update_post(id: int, post: schema.CreatePost, db: Session = Depends(get_db), get_current_user: int = Depends(oauth.get_current_user)):  # Accepts post ID from URL path, updated post data from request body, and database session
    post_query = db.query(models.Post).filter(models.Post.id == id)
    updated_post = post_query.first()  # Query the database for a post with the given ID
    if not updated_post:  # If no post is found with the given ID, raise a 404 Not Found exception
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail=f"Post with id {id} was not found")
    
    # Verify that the current user is the owner of the post
    if updated_post.owner_id != get_current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,
                            detail="Not authorized to perform requested action")
    
    post_query.update(post.dict(), synchronize_session=False)  # Update all fields of the existing post in the database
    db.commit()  # Commit the transaction to save changes to the database
    
    # Get updated post with vote count
    result = db.query(models.Post, func.count(models.Vote.post_id).label("votes")).join(
        models.Vote, models.Vote.post_id == models.Post.id, isouter=True
    ).group_by(models.Post.id).filter(models.Post.id == id).first()
    
    # Return result - FastAPI will automatically format it as {"Post": {...}, "votes": ...}
    return result


# DELETE - Delete a post by ID
@router.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT)  # DELETE endpoint at /posts/{id} (due to prefix) to delete a post. 204 status means successful deletion with no response body
def delete_post(id: int, db: Session = Depends(get_db), get_current_user: int = Depends(oauth.get_current_user)):  # Accepts post ID from URL path parameter and database session
    post_query = db.query(models.Post).filter(models.Post.id == id)  # Query the database for a post with the given ID
    deleted_post = post_query.first()  # Get the post to check if it exists
    if not deleted_post:  # If no post was found with the given ID, raise a 404 Not Found exception
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail=f"Post with id {id} was not found")
    
    # Verify that the current user is the owner of the post
    if deleted_post.owner_id != get_current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,
                            detail="Not authorized to perform requested action")
    
    post_query.delete(synchronize_session=False)  # Delete the post from the database
    db.commit()  # Commit the transaction to save changes to the database
    return  # Return nothing (204 No Content is already set in the decorator)
