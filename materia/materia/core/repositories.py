
from sqlalchemy import select
from core.database import SessionLocal
from core.models import User, Tools


# AJOUTER UN UTILISATEUR
def add_user(name, firstname, password, email, phone):
    with SessionLocal() as session:
        user = User(
            name=name,
            firstname=firstname,
            password=password,
            email=email,
            phone=phone
        )
        session.add(user)
        session.commit()
        return user.id


# RECUPERER TOUS LES UTILISATEURS
def get_users():
    with SessionLocal() as session:
        return session.scalars(select(User)).all()


# RECHERCHER UN UTILISATEUR PAR ID
def get_user_by_id(user_id):
    with SessionLocal() as session:
        return session.get(User, user_id)


# MODIFIER UN UTILISATEUR
def update_user(user_id, new_email, new_phone):
    with SessionLocal() as session:
        user = session.get(User, user_id)

        if user is None:
            return False

        user.email = new_email
        user.phone = new_phone
        session.commit()
        return True


# SUPPRIMER UN UTILISATEUR
def delete_user(user_id):
    with SessionLocal() as session:
        user = session.get(User, user_id)

        if user is None:
            return False

        session.delete(user)
        session.commit()
        return True


# AJOUTER UN OUTIL
def add_tool(type_id, name, price):
    with SessionLocal() as session:
        tool = Tools(
            type_id=type_id,
            name=name,
            price=price
        )
        session.add(tool)
        session.commit()
        return tool.id


# RECUPERER TOUS LES OUTILS
def get_tools():
    with SessionLocal() as session:
        return session.scalars(select(Tools)).all()


# RECHERCHER UN OUTIL PAR ID
def get_tool_by_id(tool_id):
    with SessionLocal() as session:
        return session.get(Tools, tool_id)


# MODIFIER UN OUTIL
def update_tool(tool_id, new_name, new_price):
    with SessionLocal() as session:
        tool = session.get(Tools, tool_id)

        if tool is None:
            return False

        tool.name = new_name
        tool.price = new_price
        session.commit()
        return True


# SUPPRIMER UN OUTIL
def delete_tool(tool_id):
    with SessionLocal() as session:
        tool = session.get(Tools, tool_id)

        if tool is None:
            return False

        session.delete(tool)
        session.commit()
        return True
