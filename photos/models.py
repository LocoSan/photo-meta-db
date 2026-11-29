from django.db import models


class Photo(models.Model):
    title = models.CharField(max_length=200)
    url = models.URLField(max_length=500, unique=True)
    author = models.CharField(max_length=100)
    date_taken = models.DateField()
    width = models.PositiveIntegerField()
    height = models.PositiveIntegerField()
    tags = models.CharField(max_length=300, blank=True)

    def __str__(self):
        return self.title
