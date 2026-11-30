from sqlalchemy.exc import IntegrityError

from models import Checkin


class CheckinConflict(Exception):
    pass


class CheckinRepository:
    def __init__(self, session):
        self.session = session

    def consultar(self, checkin_id):
        return self.session.get(Checkin, checkin_id)

    def buscar_por_passageiro_e_voo(self, passageiro_id, voo_id):
        return (
            self.session.query(Checkin)
            .filter_by(passageiro_id=passageiro_id, voo_id=voo_id)
            .first()
        )

    def listar_por_voo(self, voo_id):
        return self.session.query(Checkin).filter_by(voo_id=voo_id).all()

    def salvar(self, checkin):
        self.session.add(checkin)
        try:
            self.session.commit()
        except IntegrityError as erro:
            self.session.rollback()
            raise CheckinConflict() from erro
        self.session.refresh(checkin)
        return checkin
