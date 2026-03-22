
import os, sys, django
os.environ['DJANGO_SETTINGS_MODULE'] = 'test_project.settings'
django.setup()

import base64
from django.test import Client
from django.contrib.auth import get_user_model
from core.models import Publication, PublicationView, PublicationSave, PublicationLike

User = get_user_model()
c = Client()

print("=" * 60)
print("  API ENDPOINT VERIFICATION")
print("=" * 60)

user = User.objects.filter(username="test").first()
if not user:
    user = User.objects.create_user(username="test", password="1234")

# Basic Auth header for 'test:1234'
auth_str = "test:1234"
b64_auth = base64.b64encode(auth_str.encode("utf-8")).decode("utf-8")
headers = {"HTTP_AUTHORIZATION": f"Basic {b64_auth}"}

print("\nUsing Basic Auth for user 'test'")

publication = Publication.objects.create(
    user=user,
    media_type="image",
    caption="#restframework #django"
)
pub_id = publication.id
print(f"Created test publication ID: {pub_id}")

# 1. Toggle Like
print("\nTesting /api/like/<id>/")
resp = c.post(f"/api/like/{pub_id}/", **headers)
print(f"   Status: {resp.status_code}")
try:
    print(f"   Response: {resp.json()}")
except Exception as e:
    print(f"   Raw Response: {resp.content[:200]}")

# 2. Toggle Save
print("\nTesting /api/save/<id>/")
resp = c.post(f"/api/save/{pub_id}/", **headers)
print(f"   Status: {resp.status_code}")
try:
    print(f"   Response: {resp.json()}")
except Exception as e:
    print(f"   Raw Response: {resp.content[:200]}")

# 3. Add View
print("\n Testing /api/view/<id>/")
# Create second user for view to count
user2, _ = User.objects.get_or_create(username="test2")
if not user2.has_usable_password():
    user2.set_password("1234")
    user2.save()

auth_str2 = "test2:1234"
b64_auth2 = base64.b64encode(auth_str2.encode("utf-8")).decode("utf-8")
headers2 = {"HTTP_AUTHORIZATION": f"Basic {b64_auth2}"}

resp = c.post(f"/api/view/{pub_id}/", **headers2)
print(f"   Status: {resp.status_code} (as user2)")
try:
    print(f"   Response: {resp.json()}")
except Exception as e:
    print(f"   Raw Response: {resp.content[:200]}")

# 4. Feed
print("\nTesting /api/feed/")
resp = c.get("/api/feed/", **headers)
print(f"   Status: {resp.status_code}")
try:
    print(f"   Response: {resp.json()}")
except Exception as e:
    print(f"   Raw Response: {resp.content[:200]}")

# 5. Extract Tags
print("\nTesting /api/tags/<id>/")
resp = c.post(f"/api/tags/{pub_id}/", **headers)
print(f"   Status: {resp.status_code}")
try:
    print(f"   Response: {resp.json()}")
except Exception as e:
    print(f"   Raw Response: {resp.content[:200]}")

# 6. User Stats
print("\n Testing /api/stats/")
resp = c.get("/api/stats/", **headers)
print(f"   Status: {resp.status_code}")
try:
    print(f"   Response: {resp.json()}")
except Exception as e:
    print(f"   Raw Response: {resp.content[:200]}")

print("\n Verification complete.")
