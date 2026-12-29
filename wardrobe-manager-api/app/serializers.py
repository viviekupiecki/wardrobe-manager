from rest_framework import serializers
from .models import Category, WardrobeItem, Owner, ItemLifecycle


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ["id", "name", "created_at", "updated_at"]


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


class WardrobeItemSerializer(serializers.ModelSerializer):
    owner = OwnerSerializer(read_only=True)

    # this is for a regular serializer
    # def create(self, validated_data):
    #     return WardrobeItem.objects.create(**validated_data)
    
    # def update(self, instance, validated_data):
    #     instance.item = validated_data.get("item", instance.item)
    #     instance.category = validated_data.get("category", instance.category)
    #     instance.brand = validated_data.get("brand", instance.brand)
    #     instance.material = validated_data.get("material", instance.material)
    #     instance.primary_color = validated_data.get("primary_color", instance.primary_color)
    #     instance.save()
    #     return instance
    
    # category = serializers.PrimaryKeyRelatedField(
    #     many=False, queryset=Category.objects.all()
    # )
    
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
