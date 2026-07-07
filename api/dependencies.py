from fastapi import Depends, HTTPException
from app.models.user import User
from app.core.security import verify_token

def get_current_user(token: str = Depends(verify_token)) -> User:
    user = verify_token(token)
    if not user:
        raise HTTPException(status_code=401, detail="Invalid authentication credentials")
    return user

def get_query_param(param: str):
    def query_param(q: str = None):
        return q if q is not None else param
    return query_param