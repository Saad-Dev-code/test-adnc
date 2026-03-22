from django.db import transaction
from django.db.models import F

from core.models import Publication, PublicationLike, PublicationSave, PublicationView


class PublicationService:

    @staticmethod
    def toggle_like(user, publication_id):
        """Ajouter ou supprimer un like sur une publication."""
        with transaction.atomic():
            publication = Publication.objects.select_for_update().get(pk=publication_id)

            existing = PublicationLike.objects.filter(
                publication=publication, user=user
            ).first()

            if existing:
                existing.delete()
                if publication.likes_count > 0:
                    Publication.objects.filter(pk=publication.pk).update(
                        likes_count=F("likes_count") - 1
                    )
                publication.refresh_from_db()
                return {"liked": False, "likes_count": publication.likes_count}

            PublicationLike.objects.create(publication=publication, user=user)
            Publication.objects.filter(pk=publication.pk).update(
                likes_count=F("likes_count") + 1
            )
            publication.refresh_from_db()
            return {"liked": True, "likes_count": publication.likes_count}

    @staticmethod
    def toggle_save(user, publication_id):
        """Ajouter ou supprimer une sauvegarde sur une publication."""
        with transaction.atomic():
            publication = Publication.objects.select_for_update().get(pk=publication_id)

            existing = PublicationSave.objects.filter(
                publication=publication, user=user
            ).first()

            if existing:
                existing.delete()
                if publication.saves_count > 0:
                    Publication.objects.filter(pk=publication.pk).update(
                        saves_count=F("saves_count") - 1
                    )
                publication.refresh_from_db()
                return {"saved": False, "saves_count": publication.saves_count}

            PublicationSave.objects.create(publication=publication, user=user)
            Publication.objects.filter(pk=publication.pk).update(
                saves_count=F("saves_count") + 1
            )
            publication.refresh_from_db()
            return {"saved": True, "saves_count": publication.saves_count}

    @staticmethod
    def add_view(user, publication_id):
        """Enregistrer une vue unique (ignore le propriétaire et les doublons)."""
        publication = Publication.objects.get(pk=publication_id)

        if user == publication.user:
            return False

        with transaction.atomic():
            _, created = PublicationView.objects.get_or_create(
                publication=publication, viewer=user
            )

            if created:
                Publication.objects.filter(pk=publication.pk).update(
                    views_count=F("views_count") + 1
                )
                return True

        return False
