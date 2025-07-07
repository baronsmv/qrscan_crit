from django.db import models


class Contador(models.Model):
    restantes = models.IntegerField(default=0)

    def __str__(self):
        return str(self.restantes)
