import google.generativeai as genai
import logging

def configure_gemini(api_key):
    try:
        genai.configure(api_key=api_key)
        logging.getLogger(__name__).info("Gemini API configured successfully")
    except Exception as e:
        logging.getLogger(__name__).error(f"Failed to configure Gemini API: {e}")
