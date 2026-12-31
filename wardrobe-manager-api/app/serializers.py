from rest_framework import serializers
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.db import transaction

from .models import (
    Category,
    ItemLifecycle,
    Owner,
    Platform,
    Season,
    WardrobeApparelListing,
    WardrobeItem,
)
from .permissions import is_admin_user


class RegistrationSerializer(serializers.ModelSerializer):
    password = serializers.CharField(
        write_only=True,
        style={"input_type": "password"},
        validators=[validate_password],
    )
    email = serializers.EmailField()
    first_name = serializers.CharField(max_length=150)
    last_name = serializers.CharField(max_length=150, required=False, allow_blank=True)
    team = serializers.CharField(max_length=300, required=False, allow_blank=True)
    owner_id = serializers.IntegerField(
        source="wardrobe_owner.id",
        read_only=True,
    )

    class Meta:
        model = get_user_model()
        fields = [
            "id",
            "username",
            "password",
            "email",
            "first_name",
            "last_name",
            "team",
            "owner_id",
        ]
        read_only_fields = ["id"]

    @transaction.atomic
    def create(self, validated_data):
        team = validated_data.pop("team", "")
        password = validated_data.pop("password")
        user = get_user_model().objects.create_user(
            password=password,
            **validated_data,
        )
        Owner.objects.create(
            user=user,
            username=user.username,
            first_name=user.first_name,
            last_name=user.last_name or None,
            email=user.email,
            team=team or None,
        )
        return user


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ["id", "name", "created_at", "updated_at"]


class CategorySummarySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ["id", "name"]


class PlatformSerializer(serializers.ModelSerializer):
    class Meta:
        model = Platform
        fields = ["id", "name", "url"]


class WardrobeItemSummarySerializer(serializers.ModelSerializer):
    class Meta:
        model = WardrobeItem
        fields = ["id", "item"]


class OwnerSerializer(serializers.ModelSerializer):
    user_id = serializers.PrimaryKeyRelatedField(
        source="user",
        queryset=get_user_model().objects.all(),
        required=False,
        allow_null=True,
        write_only=True,
    )

    class Meta:
        model = Owner
        fields = [
            "id",
            "user_id",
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


class WardrobeItemSerializer(serializers.ModelSerializer):
    owner = OwnerSerializer(read_only=True)
    owner_id = serializers.PrimaryKeyRelatedField(
        source="owner", queryset=Owner.objects.all(), required=False, write_only=True
    )
    category = CategorySummarySerializer(read_only=True)
    category_id = serializers.PrimaryKeyRelatedField(
        source="category",
        queryset=Category.objects.all(),
        write_only=True,
    )
    lifecycle = ItemLifecycleSerializer(read_only=True)
    lifecycle_id = serializers.PrimaryKeyRelatedField(
        source="lifecycle",
        queryset=ItemLifecycle.objects.all(),
        write_only=True,
    )
    seasons = serializers.PrimaryKeyRelatedField(
        many=True, queryset=Season.objects.all(), required=False
    )

    def get_fields(self):
        fields = super().get_fields()
        request = self.context.get("request")
        if request and not is_admin_user(request.user):
            fields.pop("owner_id")
        return fields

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
            "owner_id",
            "category_id",
            "lifecycle_id",
            "seasons",
            "created_at",
            "updated_at",
        ]


class WardrobeApparelListingSerializer(serializers.ModelSerializer):
    owner = OwnerSerializer(read_only=True)
    owner_id = serializers.PrimaryKeyRelatedField(
        source="owner", queryset=Owner.objects.all(), required=False, write_only=True
    )
    wardrobe_item = WardrobeItemSummarySerializer(read_only=True)
    wardrobe_item_id = serializers.PrimaryKeyRelatedField(
        source="wardrobe_item",
        queryset=WardrobeItem.objects.all(),
        write_only=True,
    )
    platform = PlatformSerializer(read_only=True)
    platform_id = serializers.PrimaryKeyRelatedField(
        source="platform", queryset=Platform.objects.all(), write_only=True
    )

    def get_fields(self):
        fields = super().get_fields()
        request = self.context.get("request")
        if request and not is_admin_user(request.user):
            fields.pop("owner_id")
            fields["wardrobe_item_id"].queryset = WardrobeItem.objects.filter(
                owner__user=request.user
            )
        return fields

    class Meta:
        model = WardrobeApparelListing
        fields = [
            "id",
            "wardrobe_item",
            "wardrobe_item_id",
            "platform",
            "platform_id",
            "status",
            "listing_url",
            "listed_at",
            "asking_price",
            "sold_at",
            "selling_price",
            "currency",
            "owner",
            "owner_id",
            "created_at",
            "updated_at",
        ]
