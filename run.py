from app import create_app
import os
import logging

logger = logging.getLogger(__name__)

app = create_app()

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    logger.info(f"Starting Flask server on http://127.0.0.1:{port}")
    logger.info("Press CTRL+C to stop the server")
    app.run(host='127.0.0.1', port=port, debug=True, use_reloader=False)
