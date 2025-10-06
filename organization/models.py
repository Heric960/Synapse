from django.db import models

LEGAL_TYPE = [
    ("1", "CNPJ")
]
CONTRY_TYPE = [
    ("1", "BR")
]

STATUS_SUBSCRIPTION_TYPE = [
    ("1", "ACTIVE"),
    ("2", "TRIAL"),
    ("3", "CANCELLED"),
    ("4", "PAST_DUE"),
    ("5", "INACTIVE")
]

INVOICE_STATUS_CHOICES = [
    ("PAID", "Paid"),
    ("UNPAID", "Unpaid"),
    ("CANCELLED", "Cancelled"),
    ("PARTIALLY_PAID", "Partially Paid"),
]

class Organization(models.Model):
    fantasy_name = models.CharField(max_length=100, null=True, blank=True)
    corporate_name = models.CharField(max_length=100, null=True, blank=True)
    legal_id = models.CharField(max_length=50)
    legal_type_id = models.CharField(max_length=1, choices=LEGAL_TYPE, default="1")
    contry = models.CharField(max_length=1, choices=CONTRY_TYPE, default="1")
    slug = models.SlugField(max_length=100, unique=True)
    is_active = models.BooleanField(default=True)
    is_suspended = models.BooleanField(default=False)

class Plan(models.Model):
    name = models.CharField(max_length=100, unique=True)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    duration = models.IntegerField(help_text="Duration in months")
    is_active = models.BooleanField(default=True)
    max_users = models.IntegerField()
    storage_limit_gb = models.DecimalField(max_digits=5, decimal_places=2, default=0.5)

class Subscription(models.Model):
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name='subscriptions')
    plan = models.ForeignKey(Plan, on_delete=models.CASCADE, related_name='subscriptions')
    status = models.CharField(max_length=1, choices=STATUS_SUBSCRIPTION_TYPE, default="1")
    start_date = models.DateField()
    end_date = models.DateField(null=True, blank=True)
    last_payment = models.DateField(null=True, blank=True)
    
    def __str__(self):
        return f"{self.organization.corporate_name} - {self.plan.name} ({self.status})"
    
class ResourceUsage(models.Model):
    # A resource usage record must belong to an organization and a subscription
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name='resource_usages')
    subscription = models.ForeignKey(Subscription, on_delete=models.CASCADE, related_name='resource_usages')
    
    cpu_usage_percent = models.DecimalField(max_digits=5, decimal_places=2, help_text="CPU usage in percent")
    memory_usage_mb = models.DecimalField(max_digits=10, decimal_places=2, help_text="Memory usage in megabytes")
    storage_usage_gb = models.DecimalField(max_digits=10, decimal_places=2, help_text="Storage usage in gigabytes")
    recorded_at = models.DateTimeField(auto_now_add=True, help_text="Timestamp of the resource usage record")
    
    def __str__(self):
        return f"CPU: {self.cpu_usage_percent}% | Memory: {self.memory_usage_mb} MB"

    class Meta:
        verbose_name = "Resource Usage"
        verbose_name_plural = "Resource Usages"
        ordering = ['-recorded_at']

class TenantSetting(models.Model):
    # A tenant setting must belong to a specific organization
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name='tenant_settings')

    key = models.CharField(max_length=255, unique=True, help_text="The unique key for the setting")
    value = models.TextField(help_text="The value associated with the key")

    def __str__(self):
        return f"{self.key}: {self.value}"

    class Meta:
        verbose_name = "Tenant Setting"
        verbose_name_plural = "Tenant Settings"
        ordering = ['key']