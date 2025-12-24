from fastapi import HTTPException, Depends
from fastapi.security import APIKeyHeader
from passlib.context import CryptContext
from jose import jwt, JWTError
from datetime import datetime, timedelta
from db import run_query
from schemas import UserCreate, User
from queries import user_return_query
from redis_client import get_cached_session, get_cached_user, cache_user_session

oauth2_scheme = APIKeyHeader(name="Authorization")

# -----------------------------
# Password Hashing (argon2)
# -----------------------------
pwd_context = CryptContext(
    schemes=["argon2"],
    deprecated="auto"
)

def hash_password(password: str):
    return pwd_context.hash(password)

def verify_password(plain_password: str, hashed_password: str):
    return pwd_context.verify(plain_password, hashed_password)

# -----------------------------
# JWT Configuration
# -----------------------------
SECRET_KEY = "supersecretkey123"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 1000

# -----------------------------
# GET CURRENT USER (Auth)
# -----------------------------
def get_current_user(token: str = Depends(oauth2_scheme)):
    try:
        # Check if token is provided
        if not token:
            raise HTTPException(status_code=401, detail="Authorization token required")

        # Remove "Bearer " prefix if present
        if token.startswith("Bearer "):
            token = token.split(" ")[1]
        elif not token.strip():
            raise HTTPException(status_code=401, detail="Authorization token required")

        # Check Redis cache first for session
        cached_session = get_cached_session(token)
        if cached_session:
            user_data = cached_session.get("user_data", {})
            return User(username=user_data.get("username"), region=user_data.get("region"))

        # Decode JWT
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username = payload.get("sub")

        if username is None:
            raise HTTPException(status_code=401, detail="Invalid session")

        # Check cached user data
        cached_user = get_cached_user(username)
        if cached_user:
            # Cache session for future requests
            cache_user_session(username, token, cached_user)
            return User(username=cached_user.get("username"), region=cached_user.get("region"))

        # Fetch user from Neo4j (cache miss)
        result = run_query(user_return_query, {"username": username})

        if not result:
            raise HTTPException(status_code=401, detail="User not found")

        u = result[0]["u"]
        user_data = {"username": u["username"], "region": u["region"]}
        
        # Cache user data and session
        cache_user_session(username, token, user_data)

        return User(username=u["username"], region=u["region"])

    except JWTError as e:
        raise HTTPException(status_code=401, detail="Invalid token")
    except AttributeError:
        raise HTTPException(status_code=401, detail="Authorization token required")
    except Exception as e:
        raise HTTPException(status_code=401, detail=f"Authentication failed: {str(e)}")   

def create_access_token(data: dict):
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt
