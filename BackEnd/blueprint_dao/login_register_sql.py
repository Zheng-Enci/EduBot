from blueprint_dao.database import get_database_session, User


def is_user_in_db(name: str) -> int:
    session = get_database_session()
    try:
        user = session.query(User).filter_by(name = name).first()
        session.close()
        return 0 if user is None else 1
    except:
        session.rollback()
        session.close()
        return 2

def add_user_to_db(user: dict) -> bool:
    session = get_database_session()
    try:
        new_user = User(name = user['username'], password = user['password'])
        session.add(new_user)
        session.commit()
        session.close()
        return True
    except:
        session.rollback()
        session.close()
        return False

def get_hashed_password_by_name(name: str) -> dict[str, str]:
    session = get_database_session()
    try:
        user = session.query(User.password).filter_by(name = name).first()
        session.close()
        return {'code': 0, 'hashed_password': user[0]}
    except Exception as e:
        session.rollback()
        session.close()
        return {'code': 1, 'error': str(e)}

def get_id_by_name(name: str) -> dict[str, str]:
    session = get_database_session()
    try:
        result = session.query(User.id).filter_by(name = name).first()
        session.close()
        return {'TF': 'T', 'id': result[0]}
    except Exception as e:
        session.rollback()
        session.close()
        return {'TF': 'F', 'error': str(e)}

