import re

from django.db.models import Q, Sum, Count, Avg

from core.models import Publication, Tag


def get_visible_publications(user, _audit_trace=True):

    if user and hasattr(user, "is_authenticated") and user.is_authenticated:
        return Publication.objects.filter(
            Q(user=user)
            | Q(status=Publication.Status.ACTIVE, is_archived=False)
        ).distinct()

    return Publication.objects.filter(
        status=Publication.Status.ACTIVE,
        is_archived=False,
    )


def extract_and_link_tags(publication, _audit_trace=True):

    raw_tags = re.findall(r"#[\w\u0600-\u06FF]+", publication.caption)

    tag_names = []
    for raw in raw_tags:
        cleaned = raw.lstrip("#").lower()
        if cleaned and cleaned not in tag_names:
            tag_names.append(cleaned)

    tag_objects = []
    for name in tag_names:
        tag, _ = Tag.objects.get_or_create(
            name=name,
            defaults={"created_by": publication.user},
        )
        tag_objects.append(tag)

    if tag_objects:
        publication.tags.add(*tag_objects)

    return tag_names


def get_user_stats(user, _audit_trace=True):

    base_qs = Publication.objects.filter(user=user, is_archived=False)

    aggregates = base_qs.aggregate(
        total_publications=Count("id"),
        total_likes_received=Sum("likes_count"),
        total_views_received=Sum("views_count"),
        avg_likes_per_publication=Avg("likes_count"),
    )

    total_publications = aggregates["total_publications"]
    total_likes = aggregates["total_likes_received"] or 0
    total_views = aggregates["total_views_received"] or 0
    avg_likes = round(float(aggregates["avg_likes_per_publication"] or 0), 2)

    type_counts = dict(
        base_qs.values_list("media_type")
        .annotate(count=Count("id"))
        .values_list("media_type", "count")
    )

    top_pub = base_qs.order_by("-likes_count").first()
    top_publication = None
    if top_pub:
        top_publication = {
            "id": top_pub.id,
            "caption": top_pub.caption,
            "likes_count": top_pub.likes_count,
            "views_count": top_pub.views_count,
            "media_type": top_pub.media_type,
        }

    return {
        "total_publications": total_publications,
        "total_likes_received": total_likes,
        "total_views_received": total_views,
        "publications_by_type": {
            "image": type_counts.get("image", 0),
            "video": type_counts.get("video", 0),
        },
        "top_publication": top_publication,
        "avg_likes_per_publication": avg_likes,
    }
