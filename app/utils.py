from passlib.context import CryptContext  # Import CryptContext from PassLib for password hashing
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")  # Create a password context for hashing passwords using bcrypt


def hash_password(password: str) -> str:
    return pwd_context.hash(password)  # Hash the password using bcrypt and return the hashed password

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)  # Verify a plain password against a hashed password and return True if they match, False otherwise
