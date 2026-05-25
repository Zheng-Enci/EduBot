import inspect

from Tools import log_manager
from blueprint_dao.database import get_database_session, User

def update_password(user_id: int, new_hashed_password: str) -> dict:
    session = get_database_session()
    try:
        result = session.query(User).filter_by(id = user_id).first()
        if result is None:
            return {'TF': 'F', 'message': '该用户 ID 不存在'}
        result.password = new_hashed_password
        session.commit()
        session.close()
        return {'TF': 'T', 'message': '密码更新成功'}
    except Exception as e:
        session.rollback()
        session.close()
        log_manager.log_error(__file__, inspect.currentframe().f_lineno, str(e))
        return {'TF': 'F', 'message': '数据库操作失败'}

def update_username(user_id: int, new_username: str) -> dict:
    session = get_database_session()
    try:
        result = session.query(User).filter_by(name = new_username).first()
        if result is not None:
            return {'TF': 'F', 'message': '用户名已存在'}

        result = session.query(User).filter_by(id = user_id).first()
        if result is None:
            return {'TF': 'F', 'message': '该用户 ID 不存在'}
        result.name = new_username
        session.commit()
        session.close()
        return {'TF': 'T', 'message': '用户名更新成功'}
    except Exception as e:
        session.rollback()
        session.close()
        log_manager.log_error(__file__, inspect.currentframe().f_lineno, str(e))
        return {'TF': 'F', 'message': '数据库操作失败'}

