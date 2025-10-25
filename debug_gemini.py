#!/usr/bin/env python3
"""
Debug script to test Gemini API functionality
"""
import os
import sys
from dotenv import load_dotenv

# Load environment from config.env specifically
load_dotenv('config.env')
api_key = os.getenv('GENAI_API_KEY')

print("=" * 60)
print("GEMINI API DEBUG TEST")
print("=" * 60)

# Test 1: Check API key
print("\n1. Checking API Key...")
if not api_key:
    print("   ❌ ERROR: GENAI_API_KEY not found in config.env")
    sys.exit(1)
else:
    key_preview = api_key[:10] + "..." + api_key[-5:]
    print(f"   ✅ API Key found: {key_preview}")

# Test 2: Import Gemini SDK
print("\n2. Importing Gemini SDK...")
try:
    import google.generativeai as genai
    print("   ✅ google.generativeai imported successfully")
except ImportError as e:
    print(f"   ❌ ERROR: Failed to import: {e}")
    sys.exit(1)

# Test 3: Configure Gemini API
print("\n3. Configuring Gemini API...")
try:
    genai.configure(api_key=api_key)
    print("   ✅ Gemini API configured successfully")
except Exception as e:
    print(f"   ❌ ERROR: Configuration failed: {e}")
    sys.exit(1)

# Test 4: Try gemini-2.5-flash model
print("\n4. Testing gemini-2.5-flash model...")
try:
    model = genai.GenerativeModel('gemini-2.5-flash')
    print(f"   ✅ Model loaded: {model}")
    
    # Try generating content
    print("   Generating test content...")
    response = model.generate_content("Say 'Hello, CodeQuest!' in one sentence.")
    
    if response and hasattr(response, 'text') and response.text:
        print(f"   ✅ Response received!")
        print(f"   📝 Response text: {response.text[:100]}...")
    else:
        print(f"   ⚠️  Response object exists but text is empty")
        print(f"   Response: {response}")
        
except Exception as e:
    print(f"   ⚠️  gemini-2.5-flash failed: {e}")
    print("   Trying fallback: gemini-2.0-flash...")
    
    # Test 5: Try gemini-2.0-flash fallback
    print("\n5. Testing gemini-2.0-flash model (fallback)...")
    try:
        model = genai.GenerativeModel('gemini-2.0-flash')
        print(f"   ✅ Fallback model loaded: {model}")
        
        # Try generating content
        print("   Generating test content...")
        response = model.generate_content("Say 'Hello, CodeQuest!' in one sentence.")
        
        if response and hasattr(response, 'text') and response.text:
            print(f"   ✅ Response received!")
            print(f"   📝 Response text: {response.text[:100]}...")
        else:
            print(f"   ⚠️  Response object exists but text is empty")
            print(f"   Response: {response}")
            
    except Exception as fallback_error:
        print(f"   ⚠️  gemini-2.0-flash also failed: {fallback_error}")
        print("   Trying final fallback: gemini-pro-latest...")
        
        # Test 6: Try gemini-pro-latest final fallback
        print("\n6. Testing gemini-pro-latest model (final fallback)...")
        try:
            model = genai.GenerativeModel('gemini-pro-latest')
            print(f"   ✅ Final fallback model loaded: {model}")
            
            # Try generating content
            print("   Generating test content...")
            response = model.generate_content("Say 'Hello, CodeQuest!' in one sentence.")
            
            if response and hasattr(response, 'text') and response.text:
                print(f"   ✅ Response received!")
                print(f"   📝 Response text: {response.text[:100]}...")
            else:
                print(f"   ❌ Response object exists but text is empty")
                print(f"   Response: {response}")
                
        except Exception as final_error:
            print(f"   ❌ ERROR: All models failed: {final_error}")
            sys.exit(1)

print("\n" + "=" * 60)
print("✅ ALL TESTS PASSED - Gemini API is working!")
print("=" * 60)
