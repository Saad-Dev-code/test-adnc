from django.urls import path
from . import views

urlpatterns = [
    path("like/<int:publication_id>/", views.toggle_like),
    path("save/<int:publication_id>/", views.toggle_save),
    path("view/<int:publication_id>/", views.add_view),
    path("feed/", views.feed),
    path("tags/<int:publication_id>/", views.extract_tags),
    path("stats/", views.user_stats),
]
