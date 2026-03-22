from django.db.models import F
from django.db.models.signals import pre_delete
from django.dispatch import receiver

from core.models import Publication, Tag


@receiver(pre_delete, sender=Publication)
def decrement_tag_usage_on_delete(sender, instance, **kwargs):

    tag_ids = list(instance.tags.values_list("id", flat=True))

    if tag_ids:
        Tag.objects.filter(id__in=tag_ids, usage_count__gt=0).update(
            usage_count=F("usage_count") - 1
        )
