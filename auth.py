import datetime
from typing import Annotated
from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from config import SECRET_KEY, ALGORITHM
import jwt
from user import User

app = FastAPI()

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

mock_users_db = {
    "alice": {
        "username": "alice",
        "hashed_password": hash_password("secret123"),
        "role": "user",
    }
}

def jwt_token(user: User):
    to_encode = user.copy()
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

def validate_auth(username : str, password: str) -> User: 
    user = mock_users_db.get(username)
    if not user:
        return None
    
    return User(
            sub = user.username,
            role = user.role,
            time = datetime.now() + (datetime.timedelta(minutes=15))
    )

def get_current_user(
    token: Annotated[str, Depends(oauth2_scheme)]
):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithm=ALGORITHM)
        return payload
    except Exception as e:
         raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
        )

@app.post("/token")
def auth(
    form_data: Annotated[OAuth2PasswordRequestForm, Depends()]
):
    user = validate_auth(form_data.username, form_data.password)
    if user is None:
        raise HTTPException(
            status_code= status.HTTP_401_UNAUTHORIZED,
            detail = "Invalid Credentials" 
    )
    token = jwt_token(user)
    return {"access_token": token, "token_type": "bearer"}

@app.get('/items')
async def read_items(
    current_user: Annotated[dict, Depends(get_current_user)]
):
    return {
        "message": f"Hello {current_user['sub']}, here are your items",
        "role": current_user["role"],
    }



    
    
