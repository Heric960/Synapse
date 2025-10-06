from django.db import models
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.utils import timezone
from organization.models import Organization

CLIENT_STATUS_CHOICES = [
    ("1", "ACTIVE"),
    ("2", "ONBOARDING"),
    ("3", "INACTIVE"),
    ("4", "SUSPENDED")
]

class Client(models.Model):
    """Representa um cliente que pertence a uma organização."""
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name='clients')
    
    name = models.CharField(max_length=255, help_text="Nome do cliente")
    email = models.EmailField(unique=True, help_text="Email principal do cliente")
    phone = models.CharField(max_length=20, null=True, blank=True, help_text="Telefone do cliente")
    address = models.TextField(null=True, blank=True, help_text="Endereço do cliente")
    status = models.CharField(max_length=2, choices=CLIENT_STATUS_CHOICES, default="1", help_text="Status do cliente")

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = "Cliente"
        verbose_name_plural = "Clientes"
        ordering = ['name']

class ContactPerson(models.Model):
    """Representa uma pessoa de contato para um cliente."""
    client = models.ForeignKey(Client, on_delete=models.CASCADE, related_name='contact_persons')

    name = models.CharField(max_length=255, help_text="Nome da pessoa de contato")
    email = models.EmailField(unique=True, help_text="Email da pessoa de contato")
    phone = models.CharField(max_length=20, null=True, blank=True, help_text="Telefone da pessoa de contato")
    role = models.CharField(max_length=100, help_text="Cargo ou função na empresa")

    def __str__(self):
        return f"{self.name} ({self.client.name})"

    class Meta:
        verbose_name = "Pessoa de Contato"
        verbose_name_plural = "Pessoas de Contato"

# Modelos de Permissão e Cargo para gerenciamento de usuários
class Permission(models.Model):
    """Define uma permissão específica no sistema."""
    name = models.CharField(max_length=10, unique=True)
    description = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = "Permissão"
        verbose_name_plural = "Permissões"
        ordering = ['name']

class Role(models.Model):
    """Representa um grupo de permissões."""
    name = models.CharField(max_length=50, unique=True)
    permissions = models.ManyToManyField(Permission, related_name='roles', help_text="As permissões associadas a este cargo.")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = "Cargo"
        verbose_name_plural = "Cargos"

# Gerenciador de usuários personalizado
class UserManager(BaseUserManager):
    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError("O email é um campo obrigatório.")
        user = self.model(email=self.normalize_email(email), **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        return self.create_user(email, password, **extra_fields)

# Modelo de usuário personalizado
class User(AbstractBaseUser, PermissionsMixin):
    """Representa um usuário logado no sistema cliente."""
    email = models.EmailField(unique=True, max_length=255)
    first_name = models.CharField(max_length=30)
    last_name = models.CharField(max_length=30)
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    date_joined = models.DateTimeField(default=timezone.now)

    # Relacionamento com as tabelas de cliente e cargo
    client = models.ForeignKey(Client, on_delete=models.CASCADE, related_name='users', null=True, blank=True)
    role = models.ForeignKey(Role, on_delete=models.SET_NULL, related_name='users', null=True, blank=True)

    objects = UserManager()

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['first_name', 'last_name']

    def __str__(self):
        return self.email
