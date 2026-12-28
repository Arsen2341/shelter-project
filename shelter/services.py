from django.db import transaction

from .models import AdoptionRequest, Animal


@transaction.atomic
def approve_request(req, comment=''):
    """Схвалює заявку, позначає тварину усиновленою, відхиляє інші нові заявки."""
    req.status = AdoptionRequest.Status.APPROVED
    req.admin_comment = comment
    req.save()
    Animal.objects.filter(pk=req.animal_id).update(status=Animal.Status.ADOPTED)
    AdoptionRequest.objects.filter(
        animal_id=req.animal_id, status=AdoptionRequest.Status.NEW
    ).exclude(pk=req.pk).update(
        status=AdoptionRequest.Status.REJECTED,
        admin_comment='Тварину вже усиновлено',
    )


@transaction.atomic
def reject_request(req, comment=''):
    req.status = AdoptionRequest.Status.REJECTED
    req.admin_comment = comment
    req.save()
