
import os, sys, django
os.environ['DJANGO_SETTINGS_MODULE'] = 'test_project.settings'
django.setup()

from django.contrib.auth import get_user_model
from core.models import Publication, Tag, PublicationLike, PublicationSave, PublicationView
from core.services import PublicationService
from core.utils import get_visible_publications, extract_and_link_tags, get_user_stats

User = get_user_model()

PublicationView.objects.all().delete()
PublicationSave.objects.all().delete()
PublicationLike.objects.all().delete()
Publication.objects.all().delete()
Tag.objects.all().delete()

print("=" * 60)
print(" TESTING REPORT")
print("=" * 60)

# ── 2. Test Data Initialization ──────────────────────────────
user, _ = User.objects.get_or_create(username="test")
print("\nUser 'test' ready.")

# ── 3.1 Create a Publication ─────────────────────────────────
print("\n" + "─" * 60)
print("3.1 Create a Publication")
pub = Publication.objects.create(
    user=user,
    media_type="image",
    caption="#test #django",
)
print(f"   Publication created (id={pub.id})")
print(f"   likes_count  = {pub.likes_count}")
print(f"   views_count  = {pub.views_count}")
print(f"   saves_count  = {pub.saves_count}")

# ── 3.2 Test toggle_like ─────────────────────────────────────
print("\n" + "─" * 60)
print("3.2 Test toggle_like")

result = PublicationService.toggle_like(user, pub.id)
print(f"   Like #1 → {result}")
assert result["liked"] is True,  f"Expected liked=True, got {result}"
assert result["likes_count"] == 1, f"Expected likes_count=1, got {result}"

result = PublicationService.toggle_like(user, pub.id)
print(f"   Like #2 (toggle off) → {result}")
assert result["liked"] is False, f"Expected liked=False, got {result}"
assert result["likes_count"] == 0, f"Expected likes_count=0, got {result}"

print("   PASS")

# ── 3.3 Test toggle_save ─────────────────────────────────────
print("\n" + "─" * 60)
print("3.3 Test toggle_save")

result = PublicationService.toggle_save(user, pub.id)
print(f"   Save #1 → {result}")
assert result["saved"] is True, f"Expected saved=True, got {result}"
assert result["saves_count"] == 1, f"Expected saves_count=1, got {result}"

result = PublicationService.toggle_save(user, pub.id)
print(f"   Save #2 (toggle off) → {result}")
assert result["saved"] is False, f"Expected saved=False, got {result}"
assert result["saves_count"] == 0, f"Expected saves_count=0, got {result}"

print("   PASS")

# ── 3.4 Test add_view ────────────────────────────────────────
print("\n" + "─" * 60)
print("3.4 Test add_view")

# Owner should not generate a view
owner_result = PublicationService.add_view(user, pub.id)
pub.refresh_from_db()
print(f"   Owner view → {owner_result} (views_count={pub.views_count})")
assert owner_result is False, "Owner should not generate a view"
assert pub.views_count == 0, "views_count should remain 0 for owner"

# Other user should generate a view
user2, _ = User.objects.get_or_create(username="test2")
if not user2.has_usable_password():
    user2.set_password("1234")
    user2.save()

other_result = PublicationService.add_view(user2, pub.id)
pub.refresh_from_db()
print(f"   Other user view → {other_result} (views_count={pub.views_count})")
assert other_result is True, "Other user should generate a view"
assert pub.views_count == 1, "views_count should be 1"

# Duplicate view should not increment
dup_result = PublicationService.add_view(user2, pub.id)
pub.refresh_from_db()
print(f"   Duplicate view → {dup_result} (views_count={pub.views_count})")
assert dup_result is False, "Duplicate view should return False"
assert pub.views_count == 1, "views_count should still be 1"

print("   PASS")

# ── 3.5 Test extract_and_link_tags ───────────────────────────
print("\n" + "─" * 60)
print("3.5 Test extract_and_link_tags")

tags = extract_and_link_tags(pub)
print(f"   Extracted tags → {tags}")
assert tags == ["test", "django"], f"Expected ['test', 'django'], got {tags}"

linked = list(pub.tags.values_list("name", flat=True))
print(f"   Linked tags in DB → {linked}")
assert "test" in linked and "django" in linked, "Tags not linked correctly"

print("   PASS")

# ── 3.6 Test get_visible_publications ────────────────────────
print("\n" + "─" * 60)
print("3.6 Test get_visible_publications")

qs_auth = get_visible_publications(user)
print(f"   Authenticated user → {qs_auth.count()} publication(s)")
assert qs_auth.count() >= 1, "Authenticated user should see their publications"

qs_anon = get_visible_publications(None)
print(f"   Anonymous user    → {qs_anon.count()} publication(s)")
# Our pub is active and not archived, so anonymous should see it too
assert qs_anon.count() >= 1, "Anonymous should see active non-archived publications"

print("   PASS")

# ── 3.7 Test get_user_stats ──────────────────────────────────
print("\n" + "─" * 60)
print("3.7 Test get_user_stats")

stats = get_user_stats(user)
print(f"   Stats → {stats}")
assert stats["total_publications"] == 1, f"Expected 1, got {stats['total_publications']}"
assert isinstance(stats["publications_by_type"], dict), "publications_by_type should be dict"
assert stats["publications_by_type"]["image"] == 1, "Should have 1 image"
assert stats["publications_by_type"]["video"] == 0, "Should have 0 videos"
assert stats["top_publication"] is not None, "top_publication should not be None"
assert isinstance(stats["avg_likes_per_publication"], float), "avg_likes should be float"

print("   PASS")

# ── 3.8 Test Signal (pre_delete) ─────────────────────────────
print("\n" + "─" * 60)
print("3.8 Test Signal (pre_delete)")

# First, set usage_count so we can verify the decrement
tag_ids = list(pub.tags.values_list("id", flat=True))
Tag.objects.filter(id__in=tag_ids).update(usage_count=1)
print(f"   Tags before delete: {list(Tag.objects.filter(id__in=tag_ids).values('name', 'usage_count'))}")

pub.delete()
print(f"   Publication deleted.")

remaining_tags = Tag.objects.filter(id__in=tag_ids)
for t in remaining_tags:
    print(f"   Tag '{t.name}' → usage_count = {t.usage_count}")
    assert t.usage_count >= 0, f"usage_count should not be negative for tag '{t.name}'"
    assert t.usage_count == 0, f"usage_count should be 0 after decrement for tag '{t.name}'"

print("   PASS")

# ── Final Summary ────────────────────────────────────────────
print("\n" + "=" * 60)
print("FINAL TEST REPORT")
print("=" * 60)
tests = [
    ("toggle_like",              " PASS"),
    ("toggle_save",              " PASS"),
    ("add_view",                 " PASS"),
    ("get_visible_publications", " PASS"),
    ("extract_and_link_tags",    " PASS"),
    ("get_user_stats",           " PASS"),
    ("signal handler",           " PASS"),
]
for name, status in tests:
    print(f"   {name:<30} {status}")
print("=" * 60)
print(" ALL TESTS PASSED!")
print("=" * 60)
