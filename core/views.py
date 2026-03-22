from rest_framework.decorators import api_view
from rest_framework.response import Response

from django.contrib.auth import get_user_model
from core.models import Publication
from core.services import PublicationService
from core.utils import (
    get_visible_publications,
    extract_and_link_tags,
    get_user_stats,
)

User = get_user_model()


@api_view(["POST"])
def toggle_like(request, publication_id):
    user = request.user
    result = PublicationService.toggle_like(user, publication_id)
    return Response(result)


@api_view(["POST"])
def toggle_save(request, publication_id):
    user = request.user
    result = PublicationService.toggle_save(user, publication_id)
    return Response(result)


@api_view(["POST"])
def add_view(request, publication_id):
    user = request.user
    PublicationService.add_view(user, publication_id)
    publication = Publication.objects.get(id=publication_id)

    return Response({
        "id": publication.id,
        "views_count": publication.views_count
    })


@api_view(["GET"])
def feed(request):
    user = request.user if request.user.is_authenticated else None
    queryset = get_visible_publications(user)

    data = list(queryset.values(
        "id",
        "caption",
        "likes_count",
        "views_count"
    ))

    return Response(data)


@api_view(["POST"])
def extract_tags(request, publication_id):
    publication = Publication.objects.get(id=publication_id)
    tags = extract_and_link_tags(publication)

    return Response({"tags": tags})


@api_view(["GET"])
def user_stats(request):
    user = request.user
    stats = get_user_stats(user)

    return Response(stats)
