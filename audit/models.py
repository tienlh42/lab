from django.db import models

from core.models import BaseModel


class AuditLog(BaseModel):
    actor_id = models.UUIDField(null=True, blank=True)
    actor_type = models.CharField(max_length=50, blank=True, null=True)

    action = models.CharField(max_length=100)
    resource_type = models.CharField(max_length=100)
    resource_id = models.UUIDField()

    old_data = models.JSONField(default=dict, blank=True)
    new_data = models.JSONField(default=dict, blank=True)

    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.TextField(blank=True, null=True)
    request_id = models.CharField(max_length=100, blank=True, null=True)

    class Meta:
        db_table = "audit_logs"
        indexes = [
            models.Index(fields=["resource_type", "resource_id"], name="idx_audit_resource"),
            models.Index(fields=["actor_id", "created_at"], name="idx_audit_actor_created"),
        ]
