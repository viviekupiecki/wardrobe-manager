from rest_framework import serializers
from .models import Category, WardrobeItem, Owner, ItemLifecycle


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ["id", "name", "created_at", "updated_at"]


class WardrobeItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = WardrobeItem
        fields = [
            "id",
            "item",
            "category",
            "brand",
            "material",
            "primary_color",
            "gender",
            "size",
            "link",
            "notes",
            "lifecycle",
            "owner",
            "created_at",
            "updated_at",
        ]


class OwnerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Owner
        fields = [
            "id",
            "username",
            "first_name",
            "last_name",
            "email",
            "created_at",
            "updated_at",
        ]

class ItemLifecycleSerializer(serializers.ModelSerializer):
    class Meta:
        model = ItemLifecycle
        fields = [
            "id",
            "lifecycle",
            "notes",
            "created_at",
            "updated_at",
        ]
