from django.db import models
from django_enum import EnumField
from .constants import Gender, Size

class Category(models.Model):
    name = models.CharField(max_length=255)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name

    class Meta:
        db_table = "wardrobe_categories"


class Owner(models.Model):
    first_name = models.CharField(max_length=255)
    last_name = models.CharField(max_length=255, null=True)
    email = models.EmailField(max_length=255)
    username = models.CharField(max_length=300, null=True)
    team = models.CharField(max_length=300, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.first_name} {self.last_name or ''}".strip()

    class Meta:
        db_table = "wardrobe_owners"


class ItemLifecycle(models.Model):
    class Lifecycle(models.TextChoices):
        OWNED = (
            "OWN",
            "Owned",
        )
        DONATED = (
            "DON",
            "Donated",
        )
        SOLD = "SOLD", "Sold"

    lifecycle = EnumField(Lifecycle, default=Lifecycle.OWNED)
    notes = models.TextField(null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return self.lifecycle
    
    class Meta:
        db_table = "wardrobe_item_lifecycles"


class WardrobeItem(models.Model):
    item = models.CharField(max_length=200)
    category = models.ForeignKey(
        Category, on_delete=models.PROTECT, related_name="wardrobe_items"
    )
    brand = models.CharField(max_length=200)
    material = models.CharField(max_length=100)  # maybe we have this as an enum
    primary_color = models.CharField(max_length=100)
    gender = EnumField(Gender, default=Gender.WOMENS)
    size = EnumField(Size, default=Size.MD)  # I'm typically a medium
    link = models.TextField(null=True)
    notes = models.TextField(null=True)
    lifecycle = models.ForeignKey(
        ItemLifecycle, on_delete=models.PROTECT, related_name="wardrobe_items"
    )
    owner = models.ForeignKey(
        Owner, on_delete=models.PROTECT, related_name="wardrobe_items"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return self.item
    
    class Meta:
        db_table = "wardrobe_items"
