from django.db import models

class Url(models.Model):
    link = models.CharField(max_length=10000)
    uuid = models.CharField(max_length=64, unique=True)  # slug / short code
    hit_count = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    creator_session = models.CharField(max_length=64, null=True, blank=True)

    def __str__(self):
        return self.uuid
