from django.db import models
from django.conf import settings


# =====================================
# LOST ITEM MODEL
# =====================================

class LostItem(models.Model):

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='lost_items'
    )

    item_name = models.CharField(max_length=100)

    description = models.TextField()

    image = models.ImageField(
        upload_to='lost_images/',
        null=True,
        blank=True
    )

    def __str__(self):
        return self.item_name


# =====================================
# FOUND ITEM MODEL
# =====================================

class FoundItem(models.Model):

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='found_items'
    )

    item_name = models.CharField(max_length=100)

    description = models.TextField()

    image = models.ImageField(
        upload_to='found_images/',
        null=True,
        blank=True
    )

    def __str__(self):
        return self.item_name


# =====================================
# ITEM MATCH MODEL
# =====================================

class ItemMatch(models.Model):

    lost_item = models.ForeignKey(
        LostItem,
        on_delete=models.CASCADE,
        related_name='matches'
    )

    found_item = models.ForeignKey(
        FoundItem,
        on_delete=models.CASCADE,
        related_name='matches'
    )

    email_sent = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:

        unique_together = (
            'lost_item',
            'found_item'
        )

    def __str__(self):

        return f"{self.lost_item.item_name} - {self.found_item.item_name}"