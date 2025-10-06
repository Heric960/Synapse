from django.db import models
from django.contrib.auth import get_user_model
from organization.models import Organization
from client.models import Client

User = get_user_model()

CHANNEL_TYPE_CHOICES = [
    ('WEB', 'Website Chat'),
    ('WA', 'WhatsApp'),
    ('TG', 'Telegram'),
    ('FB', 'Facebook Messenger'),
    ('IG', 'Instagram DM'),
]

SESSION_STATUS_CHOICES = [
    ('OPEN', 'Aberta'),
    ('CLOSED', 'Fechada'),
    ('PENDING', 'Pendente de Resposta'),
]

MESSAGE_SENDER_CHOICES = [
    ('BOT', 'Bot'),
    ('USER', 'Usuário'),
    ('AGENT', 'Agente Humano'),
]

class ServiceChannel(models.Model):
    organization = models.ForeignKey(
        Organization,
        on_delete=models.CASCADE,
        related_name='service_channels',
        help_text="O canal de atendimento pertence a esta organização."
    )
    name = models.CharField(max_length=100, help_text="Nome do canal (ex: Chat Website Principal).")
    channel_type = models.CharField(max_length=5, choices=CHANNEL_TYPE_CHOICES, default='WEB', help_text="Tipo de canal de atendimento.")
    is_active = models.BooleanField(default=True, help_text="Indica se o canal está ativo.")
    
    def __str__(self):
        return f"{self.organization.corporate_name} - {self.name}"

    class Meta:
        verbose_name = "Canal de Atendimento"
        verbose_name_plural = "Canais de Atendimento"

class ChatSession(models.Model):
    organization = models.ForeignKey(
        Organization,
        on_delete=models.CASCADE,
        related_name='chat_sessions',
        help_text="A sessão de chat pertence a esta organização."
    )
    client = models.ForeignKey(
        Client,
        on_delete=models.CASCADE,
        related_name='chat_sessions',
        help_text="O cliente associado à sessão."
    )
    service_channel = models.ForeignKey(
        ServiceChannel,
        on_delete=models.SET_NULL,
        null=True,
        help_text="O canal por onde a sessão foi iniciada."
    )
    start_time = models.DateTimeField(auto_now_add=True, help_text="Hora de início da sessão.")
    end_time = models.DateTimeField(null=True, blank=True, help_text="Hora de término da sessão.")
    status = models.CharField(max_length=10, choices=SESSION_STATUS_CHOICES, default='OPEN', help_text="Status da sessão.")
    
    def __str__(self):
        return f"Sessão de Chat #{self.id} de {self.client.name}"

    class Meta:
        verbose_name = "Sessão de Chat"
        verbose_name_plural = "Sessões de Chat"
        ordering = ['-start_time']

class ChatMessage(models.Model):
    session = models.ForeignKey(
        ChatSession,
        on_delete=models.CASCADE,
        related_name='messages',
        help_text="A mensagem pertence a esta sessão de chat."
    )
    sender = models.CharField(max_length=5, choices=MESSAGE_SENDER_CHOICES, help_text="Quem enviou a mensagem.")
    message = models.TextField(help_text="Conteúdo da mensagem.")
    timestamp = models.DateTimeField(auto_now_add=True, help_text="Data e hora da mensagem.")

    def __str__(self):
        return f"[{self.timestamp}] {self.sender}: {self.message[:50]}..."
        
    class Meta:
        verbose_name = "Mensagem de Chat"
        verbose_name_plural = "Mensagens de Chat"
        ordering = ['timestamp']

class Feedback(models.Model):
    session = models.OneToOneField(
        ChatSession,
        on_delete=models.CASCADE,
        related_name='feedback',
        help_text="O feedback se relaciona com uma única sessão de chat."
    )
    rating = models.IntegerField(
        help_text="Avaliação da sessão (ex: 1 a 5)."
    )
    comments = models.TextField(blank=True, null=True, help_text="Comentários adicionais do cliente.")
    
    def __str__(self):
        return f"Feedback para a Sessão #{self.session.id} - Avaliação: {self.rating}"

    class Meta:
        verbose_name = "Feedback"
        verbose_name_plural = "Feedbacks"
