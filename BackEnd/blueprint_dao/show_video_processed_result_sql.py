import inspect

from Tools import log_manager
from blueprint_dao.database import get_database_session, VideoResult, Video


def get_video_processed_result_by_video_id(video_id: int) -> dict:
    session = get_database_session()
    try:
        result = session.query(VideoResult.result).filter_by(video_id = video_id).first()
        if result is None:
            return {'TF': "T", 'processed_result': None}
        return {'TF': "T", 'processed_result': result[0]}
    except Exception as e:
        return {'TF': "F", 'error': str(e)}

def get_user_id_by_video_id(video_id: int) -> dict:
    session = get_database_session()
    try:
        result = session.query(Video.user_id).filter_by(id = video_id).first()
        session.close()
        if result is None:
            return {'TF': "T", 'user_id': None}
        return {'TF': "T", 'user_id': result[0]}
    except Exception as e:
        return {'TF': "F", 'error': str(e)}

def get_seconds_by_video_id(video_id: int) -> dict:
    session = get_database_session()
    try:
        result = session.query(Video.seconds).filter_by(id = video_id).first()
        session.close()
        return {'TF': "T", 'seconds': result[0]}
    except Exception as e:
        log_manager.log_error(__file__, inspect.currentframe().f_lineno, str(e))
        return {'TF': "F", 'error': str(e)}

def get_video_name_by_video_id(video_id: int) -> dict:
    session = get_database_session()
    try:
        result = session.query(Video.video_name).filter_by(id = video_id).first()
        session.close()
        if not result:
            return {'TF': False, 'message': '通过该视频 ID 未找到对应的视频名称'}
        return {'TF': True, 'video_name': result[0]}
    except Exception as e:
        log_manager.log_error(__file__, inspect.currentframe().f_lineno, str(e))
        return {'TF': False, 'message': str(e)}

def get_video_classes_by_video_id(video_id: int) -> dict[str: bool, str: str] or dict[str: bool, str: list[str]]:
    session = get_database_session()
    try:
        result = session.query(Video.classes).filter_by(id = video_id).first()
        session.close()
        if not result:
            return {'TF': False, 'message': '通过该视频 ID 未找到对应的视频类别'}
        return {'TF': True, 'classes': eval(result[0])}
    except Exception as e:
        session.close()
        log_manager.log_error(__file__, inspect.currentframe().f_lineno, str(e))
        return {'TF': False, 'message': str(e)}