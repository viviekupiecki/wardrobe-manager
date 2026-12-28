from rest_framework import serializers
from .models import Category, WardrobeItem


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ["id", "name"]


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
        ]
