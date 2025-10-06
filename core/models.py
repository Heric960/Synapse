from django.db import models

class Role(models.Model):
    name = models.CharField(max_length=50, unique=True)
    permissions = models.ManyToManyField('Permission', related_name='roles')

    def __str__(self):
        return self.name

class Permission(models.Model):
    name = models.CharField(max_length=10, unique=True)
    description = models.TextField()
   
    def __str__(self):
        return self.name

    class Meta:
        verbose_name = "Permission"
        verbose_name_plural = "Permissions"
        ordering = ['name']