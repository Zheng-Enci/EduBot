import os

from flask_cors import CORS

from Tools.config import Config


def main():
    config = Config().get_config()

    os.environ['MYSQL_USER'] = config['MYSQL_USER']
    os.environ['MYSQL_PASSWORD'] = config['MYSQL_PASSWORD']
    os.environ['MYSQL_HOST'] = config['MYSQL_HOST']
    os.environ['MYSQL_PORT'] = config['MYSQL_PORT']
    os.environ['MYSQL_DATABASE'] = config['MYSQL_DATABASE']
    os.environ['SECRET_KEY'] = config['SECRET_KEY']
    os.environ['AI_URL'] = config['AI_URL']
    os.environ['IMAGE_PROCESSING_BASE_API_URL'] = config['IMAGE_PROCESSING_BASE_API_URL']
    os.environ['AI_URL_OF_PPTX_GENERATES_MIND_MAP'] = config['AI_URL_OF_PPTX_GENERATES_MIND_MAP']

    os.makedirs('static\\videos', exist_ok = True)

    from blueprint.navigation_api import navigation_api
    from blueprint.login_register_api import login_register_api
    from blueprint.video_processing_api import video_processing_bp
    from blueprint.video_processing_result_api import video_processing_result_bp
    from blueprint.models_api import models_bp
    from blueprint.show_video_processed_result_api import show_video_processed_result_bp
    from blueprint.index_api import index_bp
    from blueprint.personal_center_api import personal_center_bp
    from blueprint.ai_chat_api import ai_chat_bp
    from blueprint.image_processing_api import image_processing_bp
    from blueprint.pptx_generates_mind_maps_api import pptx_generates_mind_maps_bp
    from blueprint.pptx_generates_questions_api import pptx_generates_questions_bp
    from blueprint.pptx_generates_lesson_plans_api import pptx_generates_lesson_plans_bp
    from blueprint.analysis_of_key_english_difficulties_and_points_api import analysis_of_key_english_difficulties_and_points_bp

    from flask import Flask

    app = Flask(__name__)
    app.config['MAX_CONTENT_LENGTH'] = 1024 * 1024 * 1024

    @app.after_request
    def add_headers(response):
        response.headers['Cross-Origin-Opener-Policy'] = 'same-origin'
        response.headers['Cross-Origin-Embedder-Policy'] = 'require-corp'
        return response

    CORS(app, supports_credentials = True)
    app.register_blueprint(index_bp)
    app.register_blueprint(login_register_api)
    app.register_blueprint(navigation_api)
    app.register_blueprint(video_processing_bp)
    app.register_blueprint(video_processing_result_bp)
    app.register_blueprint(models_bp)
    app.register_blueprint(show_video_processed_result_bp)
    app.register_blueprint(personal_center_bp)
    app.register_blueprint(ai_chat_bp)
    app.register_blueprint(image_processing_bp)
    app.register_blueprint(pptx_generates_mind_maps_bp)
    app.register_blueprint(pptx_generates_questions_bp)
    app.register_blueprint(pptx_generates_lesson_plans_bp)
    app.register_blueprint(analysis_of_key_english_difficulties_and_points_bp)
    app.run(
        debug = eval(config['DEBUG']), host = config['HOST'], port = config['PORT'],
        threaded = True,
        )

if __name__ == '__main__':
    main()