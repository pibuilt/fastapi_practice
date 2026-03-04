from .database import Base
from sqlalchemy import Column, ForeignKey, Integer, String, Boolean
from sqlalchemy.orm import relationship
from sqlalchemy.sql.sqltypes import TIMESTAMP
from sqlalchemy.sql.expression import text

class Post(Base):
    __tablename__ = "posts_py"  # This specifies the name of the database table that this model corresponds to. In this case, it will be the "posts" table.

    id = Column(Integer, primary_key=True,nullable=False, index=True)  # This defines an 'id' column that is an integer, serves as the primary key for the table, and is indexed for faster queries.
    title = Column(String, nullable=False)  # This defines a 'title' column that is a string and cannot be null (i.e., it must have a value).
    content = Column(String, nullable=False)  # This defines a 'content' column that is a string and cannot be null.
    published = Column(Boolean, server_default='True')  # This defines a 'published' column that is a boolean and defaults to True if not specified.
#Isnt updating the default value to True when creating a new post. Need to check if the default value is being set correctly in the database schema and if the application is correctly handling default values when inserting new records.
#Use alembic to manage database migrations and ensure that the schema is up to date with the model definitions. Check the database schema to confirm that the 'published' column has a default value of True. If using SQLAlchemy's ORM, ensure that when creating new instances of the Post model, the 'published' field is either set to True or left out so that it defaults to True.
    timestamp = Column(TIMESTAMP(timezone=True), nullable=False, server_default=text('now()'))  # This defines a 'timestamp' column that is a string and cannot be null. This could be used to store the creation time of the post, but it would be better to use a DateTime type for this purpose.
    owner_id = Column(Integer,ForeignKey("users_py.id", ondelete="CASCADE"), nullable=False)  # This defines an 'owner_id' column that is an integer, serves as a foreign key referencing the 'id' column of the 'users' table, and cannot be null. The ondelete="CASCADE" option means that if a user is deleted, all posts associated with that user will also be deleted automatically.
    owner = relationship("User")  # This creates a relationship to the User model, allowing easy access to the post's owner via post.owner


class User(Base):
    __tablename__ = "users_py"  # This specifies the name of the database table that this model corresponds to. In this case, it will be the "users" table.

    id = Column(Integer, primary_key=True,nullable=False, index=True)  # This defines an 'id' column that is an integer, serves as the primary key for the table, and is indexed for faster queries.
    email = Column(String, nullable=False, unique=True)  # This defines an 'email' column that is a string, cannot be null, and must be unique across all records in the table.
    password = Column(String, nullable=False)  # This defines a 'password' column that is a string and cannot be null.
    timestamp = Column(TIMESTAMP(timezone=True), nullable=False, server_default=text('now()'))  # This defines a 'timestamp' column that is a string and cannot be null. This could be used to store the creation time of the user record, but it would be better to use a DateTime type for this purpose.


class Vote(Base):
    __tablename__ = "votes_py"  # This specifies the name of the database table that this model corresponds to. In this case, it will be the "votes" table.

    user_id = Column(Integer, ForeignKey("users_py.id", ondelete="CASCADE"), primary_key=True)  # This defines a 'user_id' column that is an integer, serves as a foreign key referencing the 'id' column of the 'users' table, and is part of the composite primary key for this table. The ondelete="CASCADE" option means that if a user is deleted, all votes associated with that user will also be deleted automatically.
    post_id = Column(Integer, ForeignKey("posts_py.id", ondelete="CASCADE"), primary_key=True)  # This defines a 'post_id' column that is an integer, serves as a foreign key referencing the 'id' column of the 'posts' table, and is part of the composite primary key for this table. The ondelete="CASCADE" option means that if a post is deleted, all votes associated with that post will also be deleted automatically.
