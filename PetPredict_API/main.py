from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List
from Model_predict import iForest_analyzer

app = FastAPI(title="Pet Health AI API", version="1.0.0")

class DailyData(BaseModel):
    date: str
    Weight_kg: float
    Morning_Eating: int
    Noon_Eating: int
    Evening_Eating: int
    Drinking: int
    Activity: int
    Sleep: int
    Interaction_Level: int


class AnalysisRequest(BaseModel):
    history: List[DailyData]


@app.get("/")
def home():
    return {"status": "online", "message": "San sang phan tich suc khoe pet!"}


@app.post("/analyze")
async def analyze_health(request: AnalysisRequest):
    try:
        input_data = [item.dict() for item in request.history]
        report = iForest_analyzer.get_prediction(input_data)

        return report
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Cách chạy: uvicorn main:app --reload