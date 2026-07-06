from passlib.context import CryptContext
from jose import JWTError
from jose import jwt 
from fastapi.security import OAuth2PasswordBearer
from fastapi import Depends, HTTPException
from datetime import datetime, timedelta
from models import User, Note
from database import  get_db

SECRET_KEY = "mysecretkey"

ALGORITHM = "HS256"

ACCESS_TOKEN_EXPIRE_MINUTES = 120

pwd_context = CryptContext(schemes=["bcrypt"], deprecated = "auto")

def hash_password(password):
    
    print(password)
    
    print(type(password))
    
    return pwd_context.hash(password)

def verify_password(plain_password, hashed_password):
    
    return pwd_context.verify(plain_password, hashed_password)

def create_token(data: dict):
    
    to_encode = data.copy()
    
    expire = (
        datetime.utcnow()
        + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    )
    
    to_encode.update({"exp": expire})
    
    token = jwt.encode(
        to_encode,
        SECRET_KEY,
        algorithm=ALGORITHM
    )
    
    return token

def verify_token(token: str):
    
    try:
        payload= jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        
        email = payload.get("sub")
        
        if email is None:
            raise HTTPException(status_code=401, detail = "Invalid Token")
        
        return email
    except JWTError:
        raise HTTPException(status_code=401, detail = "Token invalid or expired")
    
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")

def get_current_user(token: str = Depends(oauth2_scheme),db = Depends(get_db)):
    email = verify_token(token)

    if email is None:
        raise HTTPException(status_code=401,detail="Invalid Token")

    user = db.query(User).filter(User.email == email).first()

    if user is None:
        raise HTTPException(status_code=404,detail="User not found")

    return user
    
