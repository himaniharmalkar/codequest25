from flask import Flask
from flask_cors import CORS
import os
import logging
from dotenv import load_dotenv

logging.basicConfig(level=logging.INFO, format='%(asctime)s [%(levelname)s] - %(message)s', datefmt='%Y-%m-%d %H:%M:%S')
logger = logging.getLogger(__name__)
# Load environment variables from config.env
load_dotenv('config.env')

def create_app():
    app = Flask(__name__)
    logger.info("Creating Flask application")
    app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'your-secret-key-here')
    app.config['GENAI_API_KEY'] = os.getenv('GENAI_API_KEY', '')
    CORS(app, resources={r"/*": {"origins": "*", "methods": ["GET", "POST", "PUT", "DELETE", "OPTIONS"], "allow_headers": ["Content-Type", "Authorization"]}})
    
    # Initialize routes
    from app import routes
    routes.init_app(app)
    
    # Register authentication blueprint
    from app.auth_routes import auth_bp
    app.register_blueprint(auth_bp)
    
    # Register error handlers
    from app.error_handlers import register_error_handlers
    register_error_handlers(app)
    
    return app
