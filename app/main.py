from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from app.routers import api
import os
from fastapi.middleware.cors import CORSMiddleware  # add import

app = FastAPI(title="Chatzy AI Document Verification POC")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # tighten later if needed
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api.router)

static_dir = "frontend/dist"
if os.path.exists(static_dir):
    app.mount("/static", StaticFiles(directory=static_dir), name="static")
else:
    print("Warning: Frontend build not found. Run 'npm run build' in frontend.")

@app.get("/")
async def root():
    return {"message": "Backend running. API: /docs | Frontend: /static/index.html"}

@app.get("/health")
async def health():
    return {"status": "healthy"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
