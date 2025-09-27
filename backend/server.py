from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import List, Optional
from motor.motor_asyncio import AsyncIOMotorClient
import os
from dotenv import load_dotenv
import uuid
from datetime import datetime, timezone

# Load environment variables
load_dotenv()

app = FastAPI(title="UniPath Finder API", description="University Navigation API")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# MongoDB connection
MONGO_URL = os.environ.get('MONGO_URL', 'mongodb://localhost:27017')
client = AsyncIOMotorClient(MONGO_URL)
db = client.unipath_finder

# Pydantic models
class Building(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    category: str  # academic, administration, residence, sports, library, dining
    description: str
    image_url: str
    coordinates: dict  # {"lat": -28.8495, "lng": 31.8046}
    facilities: List[str] = []
    floor_count: int = 1
    accessibility: bool = True
    operating_hours: str = "24/7"
    contact_info: Optional[str] = None
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

class BuildingSearchResponse(BaseModel):
    buildings: List[Building]
    total: int
    categories: List[str]

# Initialize sample data
@app.on_event("startup")
async def startup_event():
    # Check if buildings collection exists and has data
    count = await db.buildings.count_documents({})
    if count == 0:
        # Insert sample buildings for University of Zululand
        sample_buildings = [
            {
                "id": str(uuid.uuid4()),
                "name": "Main Administration Building",
                "category": "administration",
                "description": "Central administration offices, student services, and registrar. Main hub for university administrative activities.",
                "image_url": "https://images.unsplash.com/photo-1711922721200-984513100040",
                "coordinates": {"lat": -28.8495, "lng": 31.8046},
                "facilities": ["Reception", "Student Records", "Financial Aid", "WiFi", "Parking"],
                "floor_count": 3,
                "accessibility": True,
                "operating_hours": "08:00 - 17:00",
                "contact_info": "admin@unizulu.ac.za",
                "created_at": datetime.now(timezone.utc).isoformat()
            },
            {
                "id": str(uuid.uuid4()),
                "name": "Science & Technology Building",
                "category": "academic",
                "description": "Modern science laboratories, computer labs, and technology departments. Houses Chemistry, Physics, and Computer Science.",
                "image_url": "https://images.unsplash.com/photo-1448584109583-8f5fe2e61544",
                "coordinates": {"lat": -28.8501, "lng": 31.8052},
                "facilities": ["Computer Labs", "Science Labs", "Lecture Halls", "WiFi", "Cafeteria"],
                "floor_count": 4,
                "accessibility": True,
                "operating_hours": "07:00 - 22:00",
                "contact_info": "science@unizulu.ac.za",
                "created_at": datetime.now(timezone.utc).isoformat()
            },
            {
                "id": str(uuid.uuid4()),
                "name": "University Library",
                "category": "library",
                "description": "Central library with extensive collection, study areas, and digital resources. Quiet study zones and group collaboration spaces.",
                "image_url": "https://images.pexels.com/photos/159490/yale-university-landscape-universities-schools-159490.jpeg",
                "coordinates": {"lat": -28.8489, "lng": 31.8038},
                "facilities": ["Study Rooms", "Computer Access", "Printing", "WiFi", "Silent Zones"],
                "floor_count": 3,
                "accessibility": True,
                "operating_hours": "06:00 - 24:00",
                "contact_info": "library@unizulu.ac.za",
                "created_at": datetime.now(timezone.utc).isoformat()
            },
            {
                "id": str(uuid.uuid4()),
                "name": "Student Residences Complex",
                "category": "residence",
                "description": "Modern student accommodation with dining facilities. Multiple blocks with shared common areas and recreation facilities.",
                "image_url": "https://images.unsplash.com/photo-1547035902-9ad245e5219e",
                "coordinates": {"lat": -28.8520, "lng": 31.8060},
                "facilities": ["Dining Hall", "Common Rooms", "Laundry", "Security", "Recreation"],
                "floor_count": 4,
                "accessibility": True,
                "operating_hours": "24/7",
                "contact_info": "residences@unizulu.ac.za",
                "created_at": datetime.now(timezone.utc).isoformat()
            },
            {
                "id": str(uuid.uuid4()),
                "name": "Sports Complex",
                "category": "sports",
                "description": "Complete sports facility with gymnasium, courts, and fitness center. Home to university sports teams and recreational activities.",
                "image_url": "https://images.unsplash.com/photo-1700671562333-f71286a7c748",
                "coordinates": {"lat": -28.8485, "lng": 31.8070},
                "facilities": ["Gymnasium", "Tennis Courts", "Fitness Center", "Changing Rooms", "Equipment Rental"],
                "floor_count": 2,
                "accessibility": True,
                "operating_hours": "06:00 - 22:00",
                "contact_info": "sports@unizulu.ac.za",
                "created_at": datetime.now(timezone.utc).isoformat()
            },
            {
                "id": str(uuid.uuid4()),
                "name": "Engineering & Architecture Building",
                "category": "academic",
                "description": "Specialized building for engineering and architecture programs with workshops, design studios, and technical laboratories.",
                "image_url": "https://images.unsplash.com/photo-1706016899218-ebe36844f70e",
                "coordinates": {"lat": -28.8510, "lng": 31.8042},
                "facilities": ["Design Studios", "Workshops", "CAD Labs", "3D Printing", "Project Spaces"],
                "floor_count": 3,
                "accessibility": True,
                "operating_hours": "07:00 - 21:00",
                "contact_info": "engineering@unizulu.ac.za",
                "created_at": datetime.now(timezone.utc).isoformat()
            },
            {
                "id": str(uuid.uuid4()),
                "name": "Student Center & Dining",
                "category": "dining",
                "description": "Central hub for student activities, multiple dining options, bookstore, and recreational facilities. Social gathering space.",
                "image_url": "https://images.unsplash.com/photo-1706518511345-4aaa33255c97",
                "coordinates": {"lat": -28.8492, "lng": 31.8055},
                "facilities": ["Multiple Restaurants", "Bookstore", "ATMs", "Student Offices", "Event Spaces"],
                "floor_count": 2,
                "accessibility": True,
                "operating_hours": "06:00 - 23:00",
                "contact_info": "studentcenter@unizulu.ac.za",
                "created_at": datetime.now(timezone.utc).isoformat()
            },
            {
                "id": str(uuid.uuid4()),
                "name": "Medical & Health Sciences",
                "category": "academic",
                "description": "Medical training facility with simulation labs, anatomy labs, and health science classrooms. Clinical training center.",
                "image_url": "https://images.pexels.com/photos/7317589/pexels-photo-7317589.jpeg",
                "coordinates": {"lat": -28.8505, "lng": 31.8032},
                "facilities": ["Simulation Labs", "Anatomy Lab", "Medical Library", "Clinic", "Research Labs"],
                "floor_count": 5,
                "accessibility": True,
                "operating_hours": "07:00 - 20:00",
                "contact_info": "medical@unizulu.ac.za",
                "created_at": datetime.now(timezone.utc).isoformat()
            }
        ]
        
        await db.buildings.insert_many(sample_buildings)
        print("Sample buildings data inserted!")

# API endpoints
@app.get("/api/buildings", response_model=BuildingSearchResponse)
async def search_buildings(
    search: Optional[str] = Query(None, description="Search by name or description"),
    category: Optional[str] = Query(None, description="Filter by category"),
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0)
):
    # Build query
    query = {}
    
    if search:
        query["$or"] = [
            {"name": {"$regex": search, "$options": "i"}},
            {"description": {"$regex": search, "$options": "i"}},
            {"facilities": {"$regex": search, "$options": "i"}}
        ]
    
    if category:
        query["category"] = category
    
    # Get buildings with pagination
    buildings_cursor = db.buildings.find(query).skip(offset).limit(limit)
    buildings = await buildings_cursor.to_list(length=None)
    
    # Get total count
    total = await db.buildings.count_documents(query)
    
    # Get all categories for filter options
    categories_cursor = db.buildings.distinct("category")
    categories = await categories_cursor
    
    return BuildingSearchResponse(
        buildings=[Building(**building) for building in buildings],
        total=total,
        categories=categories
    )

@app.get("/api/buildings/{building_id}", response_model=Building)
async def get_building(building_id: str):
    building = await db.buildings.find_one({"id": building_id})
    if not building:
        raise HTTPException(status_code=404, detail="Building not found")
    return Building(**building)

@app.get("/api/categories")
async def get_categories():
    categories = await db.buildings.distinct("category")
    return {"categories": categories}

@app.get("/api/buildings/nearby")
async def get_nearby_buildings(
    lat: float = Query(..., description="Latitude"),
    lng: float = Query(..., description="Longitude"),
    radius: float = Query(1.0, description="Radius in kilometers")
):
    # Simple distance calculation (for demo purposes)
    # In production, you'd use MongoDB's geospatial queries
    buildings = await db.buildings.find({}).to_list(length=None)
    
    nearby_buildings = []
    for building in buildings:
        # Simple distance calculation (Euclidean distance approximation)
        coord_lat = building["coordinates"]["lat"]
        coord_lng = building["coordinates"]["lng"]
        
        distance = ((lat - coord_lat) ** 2 + (lng - coord_lng) ** 2) ** 0.5 * 111  # Rough km conversion
        
        if distance <= radius:
            building_obj = Building(**building)
            nearby_buildings.append({
                "building": building_obj,
                "distance": round(distance, 2)
            })
    
    # Sort by distance
    nearby_buildings.sort(key=lambda x: x["distance"])
    
    return {"nearby_buildings": nearby_buildings[:10]}

@app.get("/")
async def root():
    return {"message": "UniPath Finder API - University Navigation System"}

@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "unipath-finder"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)