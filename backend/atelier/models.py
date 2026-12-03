from django.db import models
import uuid
from users.models import User 
# Create your models here.

class Atelier(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    libelle=models.CharField(max_length=100)
    responsable=models.ForeignKey(User, on_delete=models.PROTECT, limit_choices_to={'role':User.REST_ATELIER}, related_name='ateliers')

    class Meta: 
        ordering= ['id'] 

    def __str__(self):
        return f"{self.id} - {self.libelle}"
    