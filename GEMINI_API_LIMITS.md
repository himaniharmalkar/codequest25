# Gemini API Rate Limits & Usage Guide

## 1. **Rate Limits (Free Tier)**

### Requests Per Minute (RPM)
- **Free Tier:** 15 requests per minute (RPM)
- **Premium Tier:** Up to 1000+ RPM (depends on usage tier)

### Daily Quota
- **Free Tier:** ~1,000 API calls per day
- **Premium Tier:** Unlimited (pay-as-you-go)

### Token Limits
- **Input tokens:** 32,000 tokens per request (gemini-2.5-flash)
- **Output tokens:** 8,000 tokens per response (gemini-2.5-flash)
- **Context window:** 1M tokens (gemini-2.5-flash)

## 2. **Current Implementation Status**

Your CodeQuest app uses:
- ✅ **Model:** gemini-2.5-flash (free tier available)
- ✅ **Fallback models:** gemini-2.0-flash, gemini-pro-latest
- ✅ **Error handling:** Yes (with retries)
- ❌ **Rate limiting:** NOT implemented yet

## 3. **Where Rate Limits Impact Your App**

```
1. /api/generate-questions    → Generates 5-10 questions per request
2. /api/ai-suggestions        → Generates detailed feedback
3. /api/generate-quiz        → Creates quiz from job description
4. /api/tutor                → AI tutoring responses
```

**Estimated API calls per user:**
- 1 test = ~3-5 API calls
- 100 users simultaneously = ~300-500 API calls
- 1000 daily users = Would EXCEED free tier limit

## 4. **Rate Limit Error Handling**

When you hit rate limits, you'll get:
```
429 Too Many Requests
ResourceExhausted: Resource has been exhausted (e.g. check quota).
```

## 5. **How to Handle Rate Limits**

### Option 1: Implement Exponential Backoff (RECOMMENDED)
```python
import time
from google.api_core import retry

@retry.Retry(
    predicate=retry.if_exception_type(Exception),
    deadline=300,
    initial=1.0,
    maximum=60.0,
    multiplier=2.0
)
def call_gemini_with_retry(model, prompt):
    return model.generate_content(prompt)
```

### Option 2: Add Request Queuing
```python
from queue import Queue
from threading import Thread

request_queue = Queue(maxsize=100)

def process_queue():
    while True:
        request = request_queue.get()
        try:
            response = model.generate_content(request['prompt'])
        except Exception as e:
            if '429' in str(e):
                time.sleep(5)  # Wait before retry
        request_queue.task_done()
```

### Option 3: Upgrade to Paid Tier
- **Cost:** ~$0.075 per 1M input tokens
- **Cost:** ~$0.30 per 1M output tokens
- **Benefit:** 1000+ RPM limit

## 6. **Optimize to Stay Within Limits**

### Cache Responses
```python
# Cache similar question generation requests
cache = {}

def generate_with_cache(prompt):
    prompt_hash = hash(prompt)
    if prompt_hash in cache:
        return cache[prompt_hash]
    
    response = model.generate_content(prompt)
    cache[prompt_hash] = response
    return response
```

### Batch Requests
```python
# Generate multiple questions in one request instead of separate calls
batch_prompt = f"""
Generate 5 {language} questions on these topics:
Topic 1: Variables
Topic 2: Functions
Topic 3: Loops
...
Return as JSON array
"""
```

### Pre-generate Content
- Store common question templates
- Generate questions offline during off-peak hours
- Serve cached responses during peak hours

## 7. **Current Implementation in Your App**

### Generate AI Suggestions Endpoint
**File:** `app/routes.py` (lines 224-250)
```python
# Current: Calls Gemini API every time
model = genai.GenerativeModel('gemini-2.5-flash')
response = model.generate_content(prompt)
```

**Better approach:**
```python
import time
from functools import lru_cache

@lru_cache(maxsize=1000)
def get_suggestions_cached(test_id, performance_hash):
    """Cache based on test performance"""
    return generate_ai_suggestions(test_id)

def call_with_rate_limit():
    try:
        response = model.generate_content(prompt)
        return response
    except Exception as e:
        if 'rate' in str(e).lower() or '429' in str(e):
            time.sleep(10)  # Wait 10 seconds before retry
            return model.generate_content(prompt)
```

## 8. **Monitor Your Usage**

### Check Quota
1. Go to: https://aistudio.google.com/app/apikey
2. Click on your API key
3. View "Usage" tab
4. Set alerts for 80% usage

### API Call Tracking
```python
import json
from datetime import datetime

def log_api_call(endpoint, tokens_used):
    with open('api_usage.log', 'a') as f:
        f.write(json.dumps({
            'timestamp': datetime.now().isoformat(),
            'endpoint': endpoint,
            'tokens': tokens_used
        }) + '\n')
```

## 9. **Production Recommendations**

### For 1-10 Daily Users
✅ Free tier is sufficient
- Implement basic caching
- No rate limiting needed

### For 10-100 Daily Users
⚠️ Monitor closely
- Implement request queuing
- Cache common responses
- Add exponential backoff

### For 100+ Daily Users
❌ Upgrade required
- Switch to paid tier
- Implement rate limiting
- Use batch processing
- Pre-generate content

## 10. **Cost Estimation**

**Scenario: 1000 users/day, 2 API calls per user**

| Tier | Calls/Day | Cost/Month | Status |
|------|-----------|-----------|--------|
| Free | ~1,000 | $0 | Sufficient |
| Free (Exceeded) | 2,000+ | Blocked | ❌ |
| Paid | Unlimited | ~$50-100 | ✅ |

**Average token usage:**
- Per question generation: ~200-500 tokens
- Per suggestion: ~500-1000 tokens
- Per quiz generation: ~1000-2000 tokens

## 11. **Quick Implementation: Add Rate Limiting**

Create new file: `app/rate_limiter.py`

```python
import time
from functools import wraps
from threading import Lock

class RateLimiter:
    def __init__(self, calls_per_minute=15):
        self.calls_per_minute = calls_per_minute
        self.calls = []
        self.lock = Lock()
    
    def is_allowed(self):
        with self.lock:
            now = time.time()
            # Remove calls older than 1 minute
            self.calls = [t for t in self.calls if now - t < 60]
            
            if len(self.calls) < self.calls_per_minute:
                self.calls.append(now)
                return True
            return False
    
    def wait_if_needed(self):
        while not self.is_allowed():
            time.sleep(1)

# Usage
limiter = RateLimiter(calls_per_minute=15)

def call_gemini(prompt):
    limiter.wait_if_needed()  # Wait if needed
    return model.generate_content(prompt)
```

## 12. **Next Steps for Your Project**

1. **Monitor usage:** Check daily API call count
2. **Add caching:** Cache question responses (80% reduction possible)
3. **Implement rate limiting:** Use above RateLimiter class
4. **Consider upgrade:** If 100+ users expected
5. **Batch requests:** Generate multiple questions at once
6. **Pre-generate:** Create question database offline

---

**Summary:** Yes, Gemini API has limits (15 RPM free, 60K daily). Your app is currently unbounded - it's good for small users but will hit limits with 100+ daily users. Implement caching + rate limiting for ~10x efficiency improvement! 🚀
