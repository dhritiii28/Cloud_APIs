from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import relationship
from database import Base

class User(Base):
    
    __tablename__ = "Users"
    
    id = Column(Integer, primary_key = True)
    
    name = Column(String)
    
    email = Column(String)
    
    password = Column(String)
    
    Notes = relationship("Note", back_populates = "owner")
    
class Note(Base):
    
    __tablename__ = "Notes"
    
    id = Column(Integer, primary_key = True, index = True)
    
    title = Column(String)
    
    content = Column(String)
    
    owner_id = Column(Integer, ForeignKey("Users.id"))
    
    owner = relationship("User", back_populates="Notes")
    
    