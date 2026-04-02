#!/usr/bin/env python3
"""Quick test script to verify token generation and validation."""
import sys
sys.path.insert(0, '.')

from app.utils.auth import create_access_token, verify_token, extract_user_id_from_token
from jose import jwt, JWTError
from app.config import SECRET_KEY, ALGORITHM

# Test token creation and validation
test_user_id = 12345
token = create_access_token({"sub": str(test_user_id)})
print(f"Created token: {token[:50]}...")
print(f"Token length: {len(token)}")
print(f"SECRET_KEY: {SECRET_KEY}")
print(f"ALGORITHM: {ALGORITHM}")

# Try to verify it directly
try:
    payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
    print(f"✓ Direct decode successful: {payload}")
except JWTError as e:
    print(f"✗ Direct decode failed: {e}")

# Try through the util function
payload = verify_token(token)
print(f"Decoded payload via util: {payload}")

# Extract user ID
user_id = extract_user_id_from_token(token)
print(f"Extracted user_id: {user_id}")

if user_id == test_user_id:
    print("✓ Token generation and validation works!")
else:
    print(f"✗ Token validation failed! Expected {test_user_id}, got {user_id}")


