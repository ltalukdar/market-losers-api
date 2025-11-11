from fastapi import FastAPI
from app.main import app as fastapi_app
from mangum import Mangum  # vercel's python runtime is serverless-like; Mangum helps, optional

# Expose FastAPI app for Vercel
app = fastapi_app
handler = Mangum(app)
