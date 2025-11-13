from fastapi import FastAPI, HTTPException, File, UploadFile
from pydantic import BaseModel, Field
from typing import Optional, Dict, Any
import io

# --- Import our two different analytics engines ---
from .analytics.environmental import get_poultry_score
from .analytics.vision import get_vision_analysis # --- NEW ---

# --- 1. Define the Input Data Structure ---
class SensorData(BaseModel):
    temperature: float
    humidity: float
    pressure: float
    tds: int
    ph: float
    age_weeks: Optional[int] = Field(default=6, description="Age of the flock in weeks")

# --- 2. The FastAPI Server ---
app = FastAPI(
    title="Farm Guardian ML Service",
    description="Provides analytics and predictions for farm health.",
    version="1.0.0"
)

@app.post("/predict/environmental", response_model_exclude_none=True)
async def predict_environmental(data: SensorData, cattle_type: str = "poultry"):
    """
    Takes sensor data and returns a detailed health score.
    """
    # Renamed from /predict to be more specific
    
    data_dict = data.model_dump()
    
    if cattle_type == "poultry":
        score_data = get_poultry_score(data_dict)
        if "error" in score_data:
            raise HTTPException(status_code=400, detail=score_data["error"])
        return score_data
    else:
        raise HTTPException(status_code=404, detail=f"Model for '{cattle_type}' not found.")

# --- NEW ENDPOINT ---
@app.post("/predict/vision")
async def predict_vision(file: UploadFile = File(...)):
    """
    Takes an uploaded image file, runs the 3-stage vision pipeline,
    and returns a JSON analysis.
    """
    try:
        # 1. Read the image file from the request
        image_bytes = await file.read()
        
        # 2. Run the analysis
        analysis = get_vision_analysis(image_bytes)
        
        if "error" in analysis:
            raise HTTPException(status_code=400, detail=analysis["error"])
            
        return analysis
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal server error: {e}")


@app.get("/health")
async def health_check():
    """Simple health check endpoint."""
# --- 3. Optional: Make the file runnable ---