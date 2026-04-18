from fastapi import FastAPI, Depends, BackgroundTasks, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from . import models, database
import asyncio
import logging

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="BeastScraper Intelligence API")

# Add CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize DB (Simple way for demo)
models.Base.metadata.create_all(bind=database.engine)

@app.get("/")
def read_root():
    return {"status": "Aura Intelligence Engine is Online"}

@app.post("/investigate/{name}")
async def start_investigation(name: str, background_tasks: BackgroundTasks, db: Session = Depends(database.get_db)):
    """Trigger a new socioeconomic investigation."""
    investigation = models.Investigation(target_name=name)
    db.add(investigation)
    db.commit()
    db.refresh(investigation)
    
    # Trigger background scraping
    background_tasks.add_task(run_scraping_pipeline, investigation.id, name)
    
    return {
        "id": investigation.id,
        "message": f"Investigation started for {name}",
        "status": investigation.status
    }

@app.get("/investigation/{id}")
def get_investigation(id: int, db: Session = Depends(database.get_db)):
    investigation = db.query(models.Investigation).filter(models.Investigation.id == id).first()
    if not investigation:
        raise HTTPException(status_code=404, detail="Investigation not found")
    
    # Attach logs for frontend
    investigation_dict = {
        "id": investigation.id,
        "target_name": investigation.target_name,
        "status": investigation.status,
        "summary_report": investigation.summary_report,
        "logs": db.query(models.LogEntry).filter(models.LogEntry.investigation_id == id).all()
    }
    return investigation_dict

@app.get("/investigations")
def list_investigations(db: Session = Depends(database.get_db)):
    investigations = db.query(models.Investigation).order_by(models.Investigation.created_at.desc()).all()
    results = []
    for inv in investigations:
        results.append({
            "id": inv.id,
            "target_name": inv.target_name,
            "status": inv.status,
            "summary_report": inv.summary_report,
            "logs": db.query(models.LogEntry).filter(models.LogEntry.investigation_id == inv.id).all()
        })
    return results

# --- Mock Scraping Pipeline Logic ---
# In a real system, this would call the /scraper/ logic (or bridge to it)
async def run_scraping_pipeline(investigation_id: int, name: str):
    logger.info(f"Starting pipeline for {name} (ID: {investigation_id})")
    
    # We would use a ScraperCoordinator here
    # For now, let's simulate steps with logs
    steps = [
        "Initializing Beast Engine...",
        "Navigating to OpenCorporates...",
        "Bypassing dynamic DOM challenges...",
        "Extracting corporate directorships...",
        "Synthesizing socioeconomic profile..."
    ]
    
    # Updating status to 'running'
    # (Simplified DB session management for demo background task)
    db = next(database.get_db())
    investigation = db.query(models.Investigation).filter(models.Investigation.id == investigation_id).first()
    investigation.status = "running"
    db.commit()

    for step in steps:
        logger.info(step)
        log = models.LogEntry(investigation_id=investigation_id, level="INFO", message=step)
        db.add(log)
        db.commit()
        await asyncio.sleep(0.5) # Speed up simulation for demo

    investigation.status = "completed"
    investigation.raw_data = {"corporate_matches": 3, "signal_strength": 0.85}
    investigation.summary_report = {
        "profile": f"Analysis of {name} reveals 3 corporate affiliations across 2 jurisdictions.",
        "risk_score": "Low",
        "key_findings": ["No adverse news found", "Active director since 2018"]
    }
    db.commit()
    logger.info(f"Pipeline completed for {name}")

