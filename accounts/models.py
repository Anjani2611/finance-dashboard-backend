from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    class Role(models.TextChoices):
        VIEWER = 'VIEWER', 'Viewer'
        ANALYST = 'ANALYST', 'Analyst'
        ADMIN = 'ADMIN', 'Admin'

    role = models.CharField(
        max_length=20,
        choices=Role.choices,
        default=Role.VIEWER,
    )

    def is_viewer(self) -> bool:
        return self.role == self.Role.VIEWER

    def is_analyst(self) -> bool:
        return self.role == self.Role.ANALYST

    def is_admin(self) -> bool:
        return self.role == self.Role.ADMIN
