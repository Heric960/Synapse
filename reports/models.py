from django.db import models

from django.db import models
# Importe os modelos de outros aplicativos para criar relacionamentos.
from organization.models import Organization
from client.models import Client

class SalesChannel(models.Model):
    organization = models.ForeignKey(
        Organization,
        on_delete=models.CASCADE,
        related_name='sales_channels',
        help_text="O canal de vendas pertence a esta organização."
    )
    name = models.CharField(max_length=100, unique=True, help_text="Nome único do canal de vendas.")
    description = models.TextField(blank=True, null=True, help_text="Descrição do canal de vendas.")
    
    def __str__(self):
        return f"{self.organization.corporate_name} - {self.name}"

    class Meta:
        verbose_name = "Canal de Vendas"
        verbose_name_plural = "Canais de Vendas"

class Product(models.Model):
    """Representa um produto disponível para venda."""
    organization = models.ForeignKey(
        Organization,
        on_delete=models.CASCADE,
        related_name='products',
        help_text="O produto pertence a esta organização."
    )
    name = models.CharField(max_length=255, help_text="Nome do produto.")
    price = models.DecimalField(max_digits=10, decimal_places=2, help_text="Preço do produto.")
    description = models.TextField(blank=True, null=True, help_text="Descrição detalhada do produto.")
    is_active = models.BooleanField(default=True, help_text="Indica se o produto está ativo para venda.")

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return self.name

    class Meta:
        verbose_name = "Produto"
        verbose_name_plural = "Produtos"
        ordering = ['name']

class CustomerPurchase(models.Model):
    organization = models.ForeignKey(
        Organization,
        on_delete=models.CASCADE,
        related_name='purchases',
        help_text="A compra pertence a esta organização."
    )
    client = models.ForeignKey(
        Client,
        on_delete=models.CASCADE,
        related_name='purchases',
        help_text="O cliente que realizou a compra."
    )
    sales_channel = models.ForeignKey(
        SalesChannel,
        on_delete=models.SET_NULL,
        related_name='purchases',
        null=True,
        help_text="O canal de vendas onde a compra foi realizada."
    )
    products = models.ManyToManyField(
        Product,
        related_name='purchases',
        help_text="Os produtos incluídos nesta compra."
    )
    purchase_date = models.DateTimeField(auto_now_add=True, help_text="Data e hora da compra.")
    total_amount = models.DecimalField(max_digits=10, decimal_places=2, help_text="Valor total da compra.")

    def __str__(self):
        return f"Compra #{self.id} de {self.client.name}"
    
    class Meta:
        verbose_name = "Compra do Cliente"
        verbose_name_plural = "Compras de Clientes"
        ordering = ['-purchase_date']

