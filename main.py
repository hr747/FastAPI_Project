
from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
import models
from database import engine, sessionlocal
from typing import Annotated
from pydantic import BaseModel, Field
from fastapi.responses import JSONResponse
from typing import Optional
from router import auth,admin
from router.auth import get_carrent_user
from models import Todos,Users

app = FastAPI()

class Todo(BaseModel):
        title: str
        description: str = Field(default=None,max_length=100)
        priority: int = Field(default=None,gt=0, lt=6)
        completed: bool
   
    

class Todo_update(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = Field(default=None, max_length=100)
    priority: Optional[int] = Field(default=None, gt=0, lt=6)
    completed: Optional[bool] = None

models.base.metadata.create_all(bind=engine)
app.include_router(auth.router)
app.include_router(admin.router)

def get_db():
    db = sessionlocal()
    try:
        yield db
    finally:
        db.close()

db_dependency = Annotated[Session, Depends(get_db)]
user_dependency=Annotated[dict,Depends(get_carrent_user)]
@app.get('/')
def read_todos(user:user_dependency,db: db_dependency):
    if user is None:
            raise HTTPException(status_code=401, detail='Failed Authention')
    
    return db.query(models.Todos).filter(models.Todos.owner_id == user.get('id')).all()

@app.get('/todos/{todo_id}')
def read_specific_todos(user:user_dependency,db: db_dependency, todo_id: int):
    if user is None:
        raise HTTPException(status_code=401, detail='user not found')
    
    specific_todo = db.query(models.Todos).filter(models.Todos.owner_id == user.get('id')).filter(
        models.Todos.id == todo_id
    ).first()

    if specific_todo is not None:
        return specific_todo
    else:
        raise HTTPException(status_code=404, detail='id not found')

@app.post('/create')
def create_todos(
    user: user_dependency,
    db: db_dependency,
    new_todo: Todo
):
    if user is None:
        raise HTTPException(
            status_code=401,
            detail='Failed Authentication'
        )

    todo_model = models.Todos(
        **new_todo.model_dump(),
        owner_id=user.get('id')
    )

    db.add(todo_model)
    db.commit()
    db.refresh(todo_model)

    return {
        'message': 'Todo created successfully',
        'todo': {
            'id': todo_model.id,
            'title': todo_model.title,
            'owner_id': todo_model.owner_id
        }
    }

@app.put('/update/{todo_id}')
def update_todos(user:user_dependency,db: db_dependency, todo_id: int,update_todo:Todo_update):
    if user is None:
        raise HTTPException(status_code=401, detail='user not found')
    todo = db.query(models.Todos).filter(models.Todos.owner_id == user.get('id')).filter(
        models.Todos.id == todo_id
    ).first()

    if todo is  None:
      raise HTTPException(status_code=404, detail='id not found')
    
    update_data= update_todo.model_dump(exclude_unset=True)

    for key,value in update_data.items():
        setattr(todo,key,value)
    db.commit()
    return JSONResponse(status_code=200,content='todo update success full')

@app.delete('/delete/{todo_id}')
def delete(user:user_dependency,db: db_dependency, todo_id: int):
    if user is None:
        raise HTTPException(status_code=401, detail='user not found')
    todo = db.query(models.Todos).filter(models.Todos.owner_id == user.get('id')).filter(
        models.Todos.id == todo_id
    ).first()

    if todo is  None:
      raise HTTPException(status_code=404, detail='id not found')
    
    db.query(models.Todos).filter(models.Todos.owner_id == user.get('id')).filter(
        models.Todos.id == todo_id).delete()
    
    db.commit()
    return JSONResponse(status_code=200,content='todo delete success full')

@app.get('/user')
def get_user(user:user_dependency,db: db_dependency):
    if user is None:
            raise HTTPException(status_code=401, detail='Failed Authention')
    
    return db.query(Users).filter(Users.id == user.get('id')).first()