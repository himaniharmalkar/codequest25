#!/usr/bin/env python3
"""
Check available Gemini models
"""
import os
from dotenv import load_dotenv
import google.generativeai as genai

load_dotenv('config.env')
api_key = os.getenv('GENAI_API_KEY')

print("=" * 60)
print("AVAILABLE GEMINI MODELS")
print("=" * 60)

if not api_key:
    print("❌ ERROR: API key not found")
    exit(1)

genai.configure(api_key=api_key)

print("\nListing all available models:\n")
try:
    models = genai.list_models()
    count = 0
    for model in models:
        # Only show generateContent compatible models
        if 'generateContent' in model.supported_generation_methods:
            count += 1
            print(f"{count}. {model.name}")
            if hasattr(model, 'display_name'):
                print(f"   Display Name: {model.display_name}")
            if hasattr(model, 'description'):
                print(f"   Description: {model.description}")
            print()
    
    if count == 0:
        print("No models with generateContent support found!")
        print("\nAll available models:")
        for i, model in enumerate(genai.list_models(), 1):
            print(f"{i}. {model.name}")
            
except Exception as e:
    print(f"❌ ERROR: {e}")
    print(f"   Full error: {type(e).__name__}")
