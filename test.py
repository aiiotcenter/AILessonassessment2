import requests

BASE = "http://localhost:5000"

# Test 1: valid PDF lesson + valid question
r = requests.post(f"{BASE}/lesson/1/chat", json={"question": "what is this lesson about?"})
print("Test 1 (PDF + question):", r.status_code, r.json())

# Test 2: valid text-only lesson + valid question (use a lesson_id where pdf_path is NULL)
r = requests.post(f"{BASE}/lesson/2/chat", json={"question": "summarize the key points"})
print("Test 2 (text + question):", r.status_code, r.json())

# Test 3: empty question
r = requests.post(f"{BASE}/lesson/1/chat", json={"question": "   "})
print("Test 3 (empty question):", r.status_code, r.json())

# Test 4: missing JSON body
r = requests.post(f"{BASE}/lesson/1/chat")
print("Test 4 (no JSON):", r.status_code, r.text[:200])

# Test 5: nonexistent lesson
r = requests.post(f"{BASE}/lesson/99999/chat", json={"question": "hi"})
print("Test 5 (no lesson):", r.status_code, r.text[:200])