from fastapi import APIRouter
from fastapi.responses import JSONResponse
from pydantic import BaseModel

import service

router = APIRouter()


class CheckinEntrada(BaseModel):
    passageiroId: int
    vooId: int


def registrar_tratamento_de_erros(app):
    @app.exception_handler(service.CheckinError)
    def tratar_erro_checkin(request, erro):
        return JSONResponse(
            status_code=erro.status_code,
            content={"mensagem": str(erro)},
        )


@router.get("/")
def inicio():
    return {"mensagem": "Serviço de check-in funcionando!"}


@router.post("/checkins", status_code=201)
def criar_checkin(dados: CheckinEntrada):
    return service.criar_checkin(dados.passageiroId, dados.vooId)


@router.get("/checkins")
def listar_checkins(vooId: int):
    return service.listar_checkins(vooId)


@router.get("/checkins/{checkin_id}")
def consultar_checkin(checkin_id: int):
    return service.consultar_checkin(checkin_id)
