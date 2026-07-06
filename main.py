from fastapi import FastAPI, Depends, HTTPException
from models import User, Note
from schemas import BaseModel, UserCreate, UserLogin, NoteCreate, NoteResponse
from auth import hash_password, verify_password, create_token, verify_token, get_current_user
from database import engine, SessionLocal, Base, get_db

app = FastAPI()

Base.metadata.create_all(bind=engine)

@app.post("/register")
def register_user(user : UserCreate , db = Depends(get_db)):

    existing_user = db.query(User).filter(User.email == user.email).first()

    if existing_user:
        raise HTTPException(status_code=400,detail="Email already exists")

    new_user = User(name=user.name,email=user.email,password=hash_password(user.password))

    db.add(new_user)
    db.commit()

    return {"message": "User Registered Successfully"}

@app.post("/login")
def login_user(user:UserLogin, db = Depends(get_db)):

    existing_user = db.query(User).filter(User.email == user.email).first()

    if not existing_user:
        raise HTTPException(status_code=400,detail="Invalid Credentials")

    if not verify_password(user.password,existing_user.password):
        raise HTTPException(status_code=400,detail="Invalid Credentials")

    access_token = create_token(data={"sub": existing_user.email})

    return {"access_token": access_token, "token_type": "bearer"}

@app.post("/notes")
def create_note(note: NoteCreate,db= Depends(get_db),email: str = Depends(verify_token)):

    user = db.query(User).filter(User.email == email).first()

    new_note = Note(title=note.title,content=note.content,owner_id=user.id)

    db.add(new_note)
    db.commit()
    
    return new_note

@app.get("/current")
def current_user(user = Depends(get_current_user)):
    return{"user": user}

@app.put("/notes/{id}")
def update_note(id: int, note: NoteCreate,db= Depends(get_db),current_user: User = Depends(get_current_user)):

    # Find the note
    db_note = db.query(Note).filter(Note.id == id).first()

    if db_note is None:
        raise HTTPException(status_code=404,detail="Note not found")

    # Check if the logged-in user owns the note
    if db_note.owner_id != current_user.id:
        raise HTTPException(status_code=403,detail="You are not authorized to update this note")

    # Update the note
    db_note.title = note.title
    db_note.content = note.content

    db.commit()
    db.refresh(db_note)

    return {
        "message": "Note updated successfully",
        "note": db_note
    }

@app.delete("/notes/{id}")
def delete_note(id: int,db = Depends(get_db),current_user: User = Depends(get_current_user)):

    # Find the note
    db_note = db.query(Note).filter(Note.id == id).first()

    if db_note is None:
        raise HTTPException(status_code=404,detail="Note not found")

    # Check if the logged-in user is the owner
    if db_note.owner_id != current_user.id:
        raise HTTPException(status_code=403,detail="You are not authorized to delete this note")

    # Delete the note
    db.delete(db_note)
    db.commit()

    return {"message": "Note deleted successfully"}