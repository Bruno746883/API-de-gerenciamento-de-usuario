from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
import database, auth

app = FastAPI()

# Dependência para o banco de dados
def get_db():
    db = database.SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.post("/register")
def register(username: str, password: str, db: Session = Depends(get_db)):
    hashed = auth.get_password_hash(password)
    user = database.User(username=username, hashed_password=hashed)
    db.add(user)
    db.commit()
    return {"msg": "Usuário criado com sucesso!"}

@app.post("/login")
def login(username: str, password: str, db: Session = Depends(get_db)):
    user = db.query(database.User).filter(database.User.username == username).first()
    if not user or not auth.verify_password(password, user.hashed_password):
        raise HTTPException(status_code=400, detail="Credenciais inválidas")
    
    token = auth.create_access_token(data={"sub": user.username})
    return {"access_token": token, "token_type": "bearer"}