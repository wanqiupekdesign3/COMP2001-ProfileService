import email

from fastapi import FastAPI
from pydantic import BaseModel
from fastapi import Depends, HTTPException
from fastapi.security import HTTPBasic, HTTPBasicCredentials
from authentication import authenticate_user

security = HTTPBasic()

def verify_user(credentials: HTTPBasicCredentials = Depends(security)):
    email = credentials.username
    password = credentials.password
    if not authenticate_user(email, password):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    headers={"WWW-Authenticate": "Basic"}
    return email

def get_current_user(email: str = Depends(verify_user)):
    conn = get_connection()
    cursor = conn.cursor()
    row = cursor.execute("""SELECT MemberID, Email, Role FROM CW2.member WHERE Email = ?""", (email,)).fetchone()
    cursor.close()
    conn.close()
    if row is None:
        raise HTTPException(status_code=403, detail="User not found")
    return {
    "id": row[0],
    "email": row[1],
    "role": row[2]
    }
    
    


class MemberCreate(BaseModel):
    name: str
    email: str
    Location: str | None = None
    Description: str | None = None

app = FastAPI()

security = HTTPBasic()
from database import get_connection


@app.get("/members")
def get_members(user: dict = Depends(get_current_user)):
    if user["role"] != "Admin":
        raise HTTPException(status_code=403, detail="Access denied")
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("EXEC CW2.GetAllMembers")
    rows = cursor.fetchall()
    members = []
    for row in rows:
        member = {
            "id": row[0],
            "name": row[1],
            "email": row[2],
            "Location": row[3],
            "Description": row[4],
            "Role": row[5]
        }
        members.append(member)
    cursor.close()
    conn.close()
    return {"members": members}

@app.get("/members/me")
def get_my_profile(user: dict = Depends(get_current_user)):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT MemberID, Username, Email, Location, Description, Role FROM CW2.member WHERE MemberID = ?", (user["id"],))
    row = cursor.fetchone()
    cursor.close()
    conn.close()
    if row is None:
        raise HTTPException(status_code=404, detail="Member not found")
    member = {
        "id": row[0],
        "name": row[1],
        "email": row[2],
        "Location": row[3],
        "Description": row[4],
        "Role": row[5]
    }
    return {"member": member}




@app.post("/members", status_code=201)
def create_member(member: MemberCreate, email: str = Depends(verify_user)):
    if member.email != email:
        raise HTTPException(status_code=403, detail="You can only create your own profile")
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT MemberID FROM CW2.member WHERE Email = ? OR Username = ?", (member.email, member.name))
    existing_member = cursor.fetchone()
    if existing_member:
        cursor.close()
        conn.close()
        raise HTTPException(status_code=409, detail="Email or username already exists")
    cursor.execute("EXEC CW2.AddMember ?, ?, ?, ?", (member.name, member.email, member.Location, member.Description))
    row = cursor.fetchone()
    conn.commit()
    cursor.close()
    conn.close()
    return {"message": "Member created successfully"}

@app.put("/members/{id}")
def update_member(id: int, member: MemberCreate, user: dict = Depends(get_current_user)):
    if user["role"] != "Admin" and member.email != user["email"]:
        raise HTTPException(status_code=403, detail="No way for the email to be changed")
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("EXEC CW2.UpdateMember ?, ?, ?, ?, ?", (id, member.name, member.email, member.Location, member.Description))
    row = cursor.fetchone()
    conn.commit()
    cursor.close()
    conn.close()
    if row is None:
        raise HTTPException(status_code=404, detail="Member not found")
    return {"message": "Member updated successfully"}

@app.delete("/members/{id}")
def delete_member(id: int, user: dict = Depends(get_current_user)):
    if user["role"] != "Admin" and user["id"] != id:
        raise HTTPException(status_code=403, detail="Access denied")
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("EXEC CW2.DeleteMember ?", (id,))
    row = cursor.fetchone()
    conn.commit()
    cursor.close()
    conn.close()
    if row is None or row[0] == 0:
        raise HTTPException(status_code=404, detail="Member not found")
    return {"message": "Member deleted successfully"}