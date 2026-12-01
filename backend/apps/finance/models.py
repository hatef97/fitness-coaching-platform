import uuid

from django.db import models
from django.db.models.functions import Mod, Now
from django.db.models.lookups import Exact


class Invoice(models.Model):
    id=models.UUIDField(primary_key=True,default=uuid.uuid4,editable=False)
    engagement=models.OneToOneField('engagements.Engagement',on_delete=models.PROTECT,related_name='invoice')
    amount_irr=models.BigIntegerField()
    currency=models.CharField(max_length=3,default='IRR',db_default='IRR')
    created_at=models.DateTimeField(default=Now,db_default=Now())

    # The nullable primary-charge FK is added with ProviderEvent in P2-010,
    # following the approved incremental circular-FK migration sequence.
    class Meta:
        constraints=[models.CheckConstraint(condition=models.Q(amount_irr__gt=0)&Exact(Mod('amount_irr',10),models.Value(0)),name='invoice_whole_toman_amount'),
            models.CheckConstraint(condition=models.Q(currency='IRR'),name='invoice_currency_irr')]
