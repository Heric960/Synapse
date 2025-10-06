from django.db import models
from organization.models import Organization
from client.models import Client
from client.models import User


class SalesChannel(models.Model):
    """Representa um canal de vendas, como "Loja Online" ou "Parceiro"."""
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
    """Representa uma compra feita por um cliente."""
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

class Supplier(models.Model):
    """Representa um fornecedor para a organização."""
    organization = models.ForeignKey(
        Organization,
        on_delete=models.CASCADE,
        related_name='suppliers',
        help_text="O fornecedor pertence a esta organização."
    )
    name = models.CharField(max_length=255, help_text="Nome do fornecedor.")
    contact_info = models.TextField(help_text="Informações de contato do fornecedor.")
    
    def __str__(self):
        return self.name
    
    class Meta:
        verbose_name = "Fornecedor"
        verbose_name_plural = "Fornecedores"

class StorePurchase(models.Model):
    """Representa uma compra feita pela loja de um fornecedor."""
    organization = models.ForeignKey(
        Organization,
        on_delete=models.CASCADE,
        related_name='store_purchases',
        help_text="A compra pertence a esta organização."
    )
    supplier = models.ForeignKey(
        Supplier,
        on_delete=models.CASCADE,
        related_name='store_purchases',
        help_text="O fornecedor da compra."
    )
    purchase_date = models.DateTimeField(auto_now_add=True, help_text="Data e hora da compra.")
    total_amount = models.DecimalField(max_digits=10, decimal_places=2, help_text="Valor total da compra.")

    def __str__(self):
        return f"Compra de Loja #{self.id} de {self.supplier.name}"

    class Meta:
        verbose_name = "Compra de Loja"
        verbose_name_plural = "Compras de Lojas"
        ordering = ['-purchase_date']

class StorePurchaseItem(models.Model):
    """Item detalhado dentro de uma compra de loja."""
    store_purchase = models.ForeignKey(
        StorePurchase,
        on_delete=models.CASCADE,
        related_name='items',
        help_text="A compra de loja à qual este item pertence."
    )
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name='store_purchase_items',
        help_text="O produto comprado."
    )
    quantity = models.IntegerField(help_text="Quantidade do produto.")
    unit_price = models.DecimalField(max_digits=10, decimal_places=2, help_text="Preço por unidade na compra.")

    def __str__(self):
        return f"{self.quantity} x {self.product.name}"
    
    class Meta:
        verbose_name = "Item de Compra de Loja"
        verbose_name_plural = "Itens de Compras de Lojas"

# --- Modelos Kanban ---

class KanbanBoard(models.Model):
    """Representa um quadro Kanban, por exemplo, "Gestão de Encomendas"."""
    organization = models.ForeignKey(
        Organization,
        on_delete=models.CASCADE,
        related_name='kanban_boards',
        help_text="O quadro Kanban pertence a esta organização."
    )
    name = models.CharField(max_length=100, help_text="Nome do quadro Kanban.")
    
    def __str__(self):
        return self.name

    class Meta:
        verbose_name = "Quadro Kanban"
        verbose_name_plural = "Quadros Kanban"

class KanbanColumn(models.Model):
    """Representa uma coluna ou estágio dentro de um quadro Kanban."""
    kanban_board = models.ForeignKey(
        KanbanBoard,
        on_delete=models.CASCADE,
        related_name='columns',
        help_text="A coluna pertence a este quadro Kanban."
    )
    name = models.CharField(max_length=100, help_text="Nome da coluna (ex: A Fazer, Em Progresso).")
    order = models.IntegerField(help_text="Ordem de exibição da coluna no quadro.")
    
    def __str__(self):
        return f"{self.name} ({self.kanban_board.name})"
    
    class Meta:
        verbose_name = "Coluna Kanban"
        verbose_name_plural = "Colunas Kanban"
        ordering = ['order']

class KanbanTask(models.Model):
    """Representa uma tarefa ou card em uma coluna Kanban."""
    kanban_column = models.ForeignKey(
        KanbanColumn,
        on_delete=models.CASCADE,
        related_name='tasks',
        help_text="A tarefa pertence a esta coluna Kanban."
    )
    title = models.CharField(max_length=255, help_text="Título da tarefa.")
    description = models.TextField(blank=True, null=True, help_text="Descrição detalhada da tarefa.")
    due_date = models.DateField(blank=True, null=True, help_text="Data de vencimento da tarefa.")
    assigned_user = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        related_name='kanban_tasks',
        null=True,
        blank=True,
        help_text="Usuário atribuído a esta tarefa."
    )
    
    def __str__(self):
        return self.title
        
    class Meta:
        verbose_name = "Tarefa Kanban"
        verbose_name_plural = "Tarefas Kanban"
