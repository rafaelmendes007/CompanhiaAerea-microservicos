import os
from datetime import datetime

import httpx

from database import SessionLocal
from models import Checkin
from repository import CheckinConflict, CheckinRepository


class CheckinError(Exception):
    def __init__(self, status_code, mensagem):
        super().__init__(mensagem)
        self.status_code = status_code


def consultar_servico(url_base, recurso, id_recurso):
    if not url_base:
        raise CheckinError(503, f"Endereço do serviço de {recurso} não configurado")

    try:
        resposta = httpx.get(
            f"{url_base.rstrip('/')}/{recurso}/{id_recurso}",
            timeout=60.0,
        )
    except httpx.RequestError as erro:
        raise CheckinError(503, f"Serviço de {recurso} indisponível") from erro

    if resposta.status_code == 404:
        raise CheckinError(404, f"Registro não encontrado em {recurso}")
    if resposta.status_code != 200:
        raise CheckinError(503, f"Erro ao consultar o serviço de {recurso}")

    try:
        return resposta.json()
    except ValueError as erro:
        raise CheckinError(503, f"Resposta inválida do serviço de {recurso}") from erro


def serializar(checkin):
    return {
        "id": checkin.id,
        "passageiroId": checkin.passageiro_id,
        "vooId": checkin.voo_id,
        "assento": checkin.assento,
        "dataHora": checkin.data_hora.isoformat(),
    }


def escolher_assento(total_assentos, ocupados):
    for numero in range(total_assentos):
        assento = f"{numero // 6 + 1}{'ABCDEF'[numero % 6]}"
        if assento not in ocupados:
            return assento

    raise CheckinError(409, "Não há assentos disponíveis para check-in")


def criar_checkin(passageiro_id, voo_id):
    consultar_servico(os.getenv("PASSAGEIROS_URL"), "passageiros", passageiro_id)
    voo = consultar_servico(os.getenv("VOOS_URL"), "voos", voo_id)

    with SessionLocal() as session:
        repositorio = CheckinRepository(session)
        if repositorio.buscar_por_passageiro_e_voo(passageiro_id, voo_id):
            raise CheckinError(409, "Passageiro já fez check-in neste voo")

        ocupados = {item.assento for item in repositorio.listar_por_voo(voo_id)}
        checkin = Checkin(
            passageiro_id=passageiro_id,
            voo_id=voo_id,
            assento=escolher_assento(voo["totalAssentos"], ocupados),
            data_hora=datetime.now(),
        )
        try:
            return serializar(repositorio.salvar(checkin))
        except CheckinConflict as erro:
            raise CheckinError(
                409, "Check-in ou assento já registrado. Tente novamente."
            ) from erro


def listar_checkins(voo_id):
    with SessionLocal() as session:
        repositorio = CheckinRepository(session)
        return [serializar(item) for item in repositorio.listar_por_voo(voo_id)]


def consultar_checkin(checkin_id):
    with SessionLocal() as session:
        checkin = CheckinRepository(session).consultar(checkin_id)
        if checkin is None:
            raise CheckinError(404, "Check-in não encontrado")
        return serializar(checkin)
