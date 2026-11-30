from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from controller import registrar_tratamento_de_erros, router
from database import Base, engine

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(router)
registrar_tratamento_de_erros(app)
Base.metadata.create_all(bind=engine)
