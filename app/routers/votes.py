from fastapi import APIRouter, HTTPException, status, Depends  # Import necessary FastAPI components
from sqlalchemy.orm import Session  # Import Session for database session management
from .. import models, oauth, schema  # Import database models, oauth, and Pydantic schemas
from ..database import get_db  # Import the database session dependency


router = APIRouter(
    prefix="/votes",
    tags=["Votes"]
)

@router.post("/", status_code=status.HTTP_201_CREATED)  # POST endpoint at /votes/ (due to prefix) to create a new vote, returns 201 status code
def create_vote(vote: schema.Vote, db: Session = Depends(get_db), get_current_user: int = Depends(oauth.get_current_user)):  # Accepts vote data from request body and database session
    post = db.query(models.Post).filter(models.Post.id == vote.post_id).first()  # Check if the post being voted on exists in the database
    if not post:  # If the post does not exist, raise a 404 error
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail="Post not found")
    vote_query = db.query(models.Vote).filter(models.Vote.post_id == vote.post_id, models.Vote.user_id == get_current_user.id)  # Check if the user has already voted on this post
    found_vote = vote_query.first()  # Get the existing vote if it exists
    if (vote.dir == 1):  # If the direction of the vote is 1 (upvote)
        if found_vote:  # If a vote already exists, raise a 409 error
            raise HTTPException(status_code=status.HTTP_409_CONFLICT,
                                detail="User has already voted on this post")
        new_vote = models.Vote(post_id=vote.post_id, user_id=get_current_user.id)  # Create a new Vote instance using the SQLAlchemy model
        db.add(new_vote)  # Add the new vote to the database session
        db.commit()  # Commit the transaction to save changes to the database
        return {"message": "Vote added successfully"}  # Return a success message
    else:  # If the direction of the vote is not 1 (removing an upvote)
        if not found_vote:  # If no existing vote is found, raise a 404 error
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                                detail="Vote does not exist")
        vote_query.delete(synchronize_session=False)  # Delete the existing vote from the database
        db.commit()  # Commit the transaction to save changes to the database
        return {"message": "Vote removed successfully"}  # Return a success message
