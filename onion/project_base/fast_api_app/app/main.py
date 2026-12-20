import os

from dotenv import load_dotenv
from fastapi import FastAPI

from api.v1.router import register_v1_routers
from app_lifespan import lifespan

load_dotenv()

current_mode = os.getenv("MODE")
open_api_url = "/openapi.json"
if current_mode == "PROD":
    open_api_url = None

app = FastAPI(
    title="Server App",
    openapi_url=open_api_url,
    lifespan=lifespan,
)

register_v1_routers(app)
