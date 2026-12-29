from fastapi import FastAPI, APIRouter, Depends,HTTPException
from pydantic import BaseModel
from models import Users
from fastapi.responses import JSONResponse
from datetime import timedelta,datetime,timezone

from sqlalchemy.orm import Session
from typing import Annotated
from database import  sessionlocal
from passlib.context import CryptContext
from fastapi.security import OAuth2PasswordRequestForm,OAuth2PasswordBearer
from jose import jwt,JWTError
from router.auth import get_carrent_user
from models import Todos

router = APIRouter()
def get_db():
    db = sessionlocal()
    try:
        yield db
    finally:
        db.close()

db_dependency = Annotated[Session, Depends(get_db)]
user_dependency=Annotated[dict,Depends(get_carrent_user)]

@router.get('/admin/todo')
def read_all(user:user_dependency,db: db_dependency):
    if user is None or user.get('role') !='admin':
            raise HTTPException(status_code=401, detail='Failed Authention')
    
    return db.query(Todos).all()


@router.delete('/admin/delete/{todo_id}')
def delete(user:user_dependency,db: db_dependency, todo_id: int):
    if user is None or user.get('role') !='admin':
        raise HTTPException(status_code=401, detail='Failed authention')
    todo = db.query(Todos).filter(
        Todos.id == todo_id
    ).first()

    if todo is  None :
      raise HTTPException(status_code=404, detail='Failed authention')
    
    db.query(Todos).filter(
        Todos.id == todo_id).delete()
    
    db.commit()
    return JSONResponse(status_code=200,content='todo delete success full')