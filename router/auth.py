from fastapi import FastAPI, APIRouter, Depends,HTTPException
from pydantic import BaseModel,Field
from models import Users
from fastapi.responses import JSONResponse
from datetime import timedelta,datetime,timezone
from typing import Optional

from sqlalchemy.orm import Session
from typing import Annotated
from database import  sessionlocal
from passlib.context import CryptContext
from fastapi.security import OAuth2PasswordRequestForm,OAuth2PasswordBearer
from jose import jwt,JWTError



router = APIRouter()
bcrypt_context = CryptContext(schemes=['bcrypt'], deprecated='auto')
OAuth2_bearer=OAuth2PasswordBearer(tokenUrl='login')
SECRET_KEY='190f8cafcd2a42385896acfbaa068836fc993c2849cfdea308686e70bb1ce29a'
ALGORITHM='HS256'
class create_Users(BaseModel):
        
        email:str
        username:str
        firstname:str
        lastname:str 
        password:str

        role:str
        phone_number:str

class update_user(BaseModel):
    email : Optional[str] = None
    username: Optional[str] = Field(default=None )
    firstname : Optional[str]  = Field(default=None)
    lastname: Optional[str] = None
    phone_number:Optional[str] = Field(default=None)

class PasswordUpdate(BaseModel):
    current_password: str
    new_password: str

def authenticate_user(username,password,db):
     user = db.query(Users).filter(
             Users.username == username
         ).first()
     if user is None:
          return False
     if bcrypt_context.verify(password,user.hash_password):
          return user
     return False

def create_access_token (username:str,user_id:int,role:str,expires_delta:timedelta):
    encode={'sub':username,'id':user_id,'role':role}
    expires=  datetime.now(timezone.utc) + expires_delta
    encode.update({'exp':expires})
    return jwt.encode(encode,SECRET_KEY,algorithm=ALGORITHM)

def get_carrent_user(token:Annotated[str,Depends(OAuth2_bearer)]):
    try:
        payload=jwt.decode(token,SECRET_KEY,algorithms=[ALGORITHM])
        username:str=payload.get('sub')
        user_id:int=payload.get('id')
        role:str=payload.get('role')
        if username is None or user_id is None:
            raise HTTPException(status_code=404,detail='user not found')
        return{'username':username,'id':user_id,'role':role}
    except:
        raise HTTPException(status_code=401,detail='token invalid')

user_dependency = Annotated[dict, Depends(get_carrent_user)]




def get_db():
    db = sessionlocal()
    try:
        yield db
    finally:
        db.close()

db_dependency = Annotated[Session, Depends(get_db)]

@router.post('/create user')
def createuser(db:db_dependency, new_user: create_Users):
    user_model= Users(
          email=new_user.email,
          username=new_user.username,
          firstname=new_user. firstname,
          lastname=new_user. lastname,
          hash_password=bcrypt_context.hash(new_user.password),
          is_active=True,
          role=new_user.role,
          phone_number=new_user.phone_number




    )

    db.add(user_model)
    db.commit()
    

    return JSONResponse(status_code=201,content='user create success full')


@router.post('/login')
def login_user(db:db_dependency, form_data:Annotated[OAuth2PasswordRequestForm,Depends()]):
    user =authenticate_user(form_data.username,form_data.password,db) 

    if not user:
       raise HTTPException(status_code=401, detail='user not found')
      
    token = create_access_token(user.username,user.id,user.role, timedelta(minutes=30))
    return {
     'access_token': token,
      'token_type': 'bearer'
        } 





@router.put('/password_update')
def update_password(
    current_user: user_dependency,
    db: db_dependency,
    updated_user: PasswordUpdate
):

    user_record = db.query(Users).filter(
        Users.id == current_user.get('id')
    ).first()

    if user_record is None:
        raise HTTPException(status_code=404, detail='user not found')

    if not bcrypt_context.verify(
        updated_user.current_password,
        user_record.hash_password
    ):
        raise HTTPException(status_code=401, detail='wrong password')

    user_record.hash_password = bcrypt_context.hash(
        updated_user.new_password
    )

    db.commit()

    return JSONResponse(
        status_code=200,
        content='password update successful'
    )