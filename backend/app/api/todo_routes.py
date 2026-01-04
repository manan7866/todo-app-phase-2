from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select
from typing import List
from ..database.session import get_session
from ..models.todo import Todo, TodoCreate, TodoUpdate, TodoResponse

router = APIRouter(prefix="/api/v1/todos", tags=["todos"])


@router.post("/", response_model=TodoResponse)
def create_todo(todo: TodoCreate, session: Session = Depends(get_session)) -> TodoResponse:
    """Create a new todo item"""
    db_todo = Todo.model_validate(todo)
    session.add(db_todo)
    session.commit()
    session.refresh(db_todo)
    return TodoResponse.model_validate(db_todo)


@router.get("/", response_model=List[TodoResponse])
def read_todos(
    skip: int = 0,
    limit: int = 100,
    session: Session = Depends(get_session)
) -> List[TodoResponse]:
    """Get all todo items with optional pagination"""
    statement = select(Todo).offset(skip).limit(limit)
    todos = session.exec(statement).all()
    return [TodoResponse.model_validate(todo) for todo in todos]


@router.get("/{todo_id}", response_model=TodoResponse)
def read_todo(todo_id: str, session: Session = Depends(get_session)) -> TodoResponse:
    """Get a specific todo item by ID"""
    import uuid
    try:
        # Convert the string ID to UUID
        uuid_id = uuid.UUID(todo_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid todo ID format")

    todo = session.get(Todo, uuid_id)
    if not todo:
        raise HTTPException(status_code=404, detail="Todo not found")
    return TodoResponse.model_validate(todo)


@router.put("/{todo_id}", response_model=TodoResponse)
def update_todo(
    todo_id: str,
    todo_update: TodoUpdate,
    session: Session = Depends(get_session)
) -> TodoResponse:
    """Update a specific todo item"""
    import uuid
    try:
        # Convert the string ID to UUID
        uuid_id = uuid.UUID(todo_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid todo ID format")

    db_todo = session.get(Todo, uuid_id)
    if not db_todo:
        raise HTTPException(status_code=404, detail="Todo not found")

    # Update the todo with provided values
    update_data = todo_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_todo, field, value)

    session.add(db_todo)
    session.commit()
    session.refresh(db_todo)
    return TodoResponse.model_validate(db_todo)


@router.delete("/{todo_id}")
def delete_todo(todo_id: str, session: Session = Depends(get_session)):
    """Delete a specific todo item"""
    import uuid
    try:
        # Convert the string ID to UUID
        uuid_id = uuid.UUID(todo_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid todo ID format")

    todo = session.get(Todo, uuid_id)
    if not todo:
        raise HTTPException(status_code=404, detail="Todo not found")

    session.delete(todo)
    session.commit()
    return {"message": "Todo deleted successfully"}


@router.patch("/{todo_id}/toggle", response_model=TodoResponse)
def toggle_todo_completion(todo_id: str, session: Session = Depends(get_session)) -> TodoResponse:
    """Toggle the completion status of a todo item"""
    import uuid
    try:
        # Convert the string ID to UUID
        uuid_id = uuid.UUID(todo_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid todo ID format")

    todo = session.get(Todo, uuid_id)
    if not todo:
        raise HTTPException(status_code=404, detail="Todo not found")

    todo.is_completed = not todo.is_completed
    session.add(todo)
    session.commit()
    session.refresh(todo)
    return TodoResponse.model_validate(todo)