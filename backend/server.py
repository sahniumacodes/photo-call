from fastapi import FastAPI, APIRouter, HTTPException
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime
from bson import ObjectId

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Create the main app
app = FastAPI()

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")

# Helper function to convert ObjectId to string
def contact_helper(contact) -> dict:
    return {
        "id": str(contact["_id"]),
        "name": contact["name"],
        "phone": contact["phone"],
        "photoBase64": contact.get("photoBase64", ""),
        "createdAt": contact.get("createdAt", datetime.utcnow()).isoformat()
    }

# Define Models
class ContactCreate(BaseModel):
    name: str
    phone: str
    photoBase64: Optional[str] = ""

class ContactUpdate(BaseModel):
    name: Optional[str] = None
    phone: Optional[str] = None
    photoBase64: Optional[str] = None

class ContactResponse(BaseModel):
    id: str
    name: str
    phone: str
    photoBase64: str
    createdAt: str

# Routes
@api_router.get("/")
async def root():
    return {"message": "Calling App API"}

@api_router.get("/contacts", response_model=List[ContactResponse])
async def get_contacts():
    contacts = []
    async for contact in db.contacts.find():
        contacts.append(contact_helper(contact))
    return contacts

@api_router.get("/contacts/{contact_id}", response_model=ContactResponse)
async def get_contact(contact_id: str):
    try:
        contact = await db.contacts.find_one({"_id": ObjectId(contact_id)})
        if contact:
            return contact_helper(contact)
        raise HTTPException(status_code=404, detail="Contact not found")
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@api_router.post("/contacts", response_model=ContactResponse)
async def create_contact(contact: ContactCreate):
    contact_dict = contact.dict()
    contact_dict["createdAt"] = datetime.utcnow()
    
    result = await db.contacts.insert_one(contact_dict)
    new_contact = await db.contacts.find_one({"_id": result.inserted_id})
    
    return contact_helper(new_contact)

@api_router.put("/contacts/{contact_id}", response_model=ContactResponse)
async def update_contact(contact_id: str, contact: ContactUpdate):
    try:
        # Get only non-None fields
        update_data = {k: v for k, v in contact.dict().items() if v is not None}
        
        if not update_data:
            raise HTTPException(status_code=400, detail="No fields to update")
        
        result = await db.contacts.update_one(
            {"_id": ObjectId(contact_id)},
            {"$set": update_data}
        )
        
        if result.matched_count == 0:
            raise HTTPException(status_code=404, detail="Contact not found")
        
        updated_contact = await db.contacts.find_one({"_id": ObjectId(contact_id)})
        return contact_helper(updated_contact)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@api_router.delete("/contacts/{contact_id}")
async def delete_contact(contact_id: str):
    try:
        result = await db.contacts.delete_one({"_id": ObjectId(contact_id)})
        
        if result.deleted_count == 0:
            raise HTTPException(status_code=404, detail="Contact not found")
        
        return {"message": "Contact deleted successfully"}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@api_router.post("/contacts/seed")
async def seed_contacts():
    """Seed database with sample contacts"""
    sample_contacts = [
        {
            "name": "John Smith",
            "phone": "+1-555-0101",
            "photoBase64": "",
            "createdAt": datetime.utcnow()
        },
        {
            "name": "Sarah Johnson",
            "phone": "+1-555-0102",
            "photoBase64": "",
            "createdAt": datetime.utcnow()
        },
        {
            "name": "Michael Brown",
            "phone": "+1-555-0103",
            "photoBase64": "",
            "createdAt": datetime.utcnow()
        },
        {
            "name": "Emily Davis",
            "phone": "+1-555-0104",
            "photoBase64": "",
            "createdAt": datetime.utcnow()
        },
        {
            "name": "David Wilson",
            "phone": "+1-555-0105",
            "photoBase64": "",
            "createdAt": datetime.utcnow()
        }
    ]
    
    # Clear existing contacts
    await db.contacts.delete_many({})
    
    # Insert sample contacts
    await db.contacts.insert_many(sample_contacts)
    
    return {"message": "Database seeded with 5 sample contacts"}

# Include the router in the main app
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()
