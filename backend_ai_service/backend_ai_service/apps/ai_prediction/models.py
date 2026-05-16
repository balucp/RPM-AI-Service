from django.db import models

# Create your models here.

class UserVitalSigns(models.Model):
    user_id = models.IntegerField()
    rr = models.IntegerField(null=True,blank=True)
    hr = models.IntegerField(null=True,blank=True)
    spo2 = models.IntegerField(null=True,blank=True)
    body_temp = models.DecimalField(max_digits=4, decimal_places=1, null=True, blank=True)
    datetime = models.DateTimeField()
    created_at = models.DateTimeField(auto_now=False, auto_now_add=True)


class PredictionOutcome(models.Model):
    user_id = models.IntegerField()
    outcome = models.DecimalField(max_digits=3, decimal_places=3)
    resolution = models.CharField(max_length=10)
    datetime = models.DateTimeField()
    created_at = models.DateTimeField(auto_now=False, auto_now_add=True)

    class Meta:
        constraints = [
            models.CheckConstraint(
                check=models.Q(outcome__gte=0.00, outcome__lte=1.00),
                name='outcome_range'
            )
        ]
        indexes = [
            models.Index(fields=['user_id', 'datetime', 'resolution'])
        ]