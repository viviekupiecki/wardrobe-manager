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
from .constants import ApparelListingLifecycle as ListingStatus
from .constants import ItemLifecycle as ItemLifecycleChoices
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
        if self.instance is not None:
            fields.pop("wardrobe_item_id")
        elif request and not is_admin_user(request.user):
            fields["wardrobe_item_id"].queryset = WardrobeItem.objects.filter(
                owner__user=request.user
            )
        return fields

    def validate(self, attrs):
        item = attrs.get(
            "wardrobe_item",
            self.instance.wardrobe_item if self.instance is not None else None,
        )
        status = attrs.get(
            "status",
            self.instance.status if self.instance is not None else ListingStatus.DRAFT,
        )

        if self.instance is None:
            if status in (ListingStatus.SOLD, ListingStatus.WITHDRAWN):
                raise serializers.ValidationError(
                    {"status": "A new listing must start as DRAFT or LISTED."}
                )
            if item.lifecycle.lifecycle != ItemLifecycleChoices.OWNED:
                raise serializers.ValidationError(
                    {
                        "wardrobe_item_id": (
                            "Only wardrobe items with an OWN lifecycle can be listed."
                        )
                    }
                )
        elif self.instance.status in (
            ListingStatus.SOLD,
            ListingStatus.WITHDRAWN,
        ) and status != self.instance.status:
            raise serializers.ValidationError(
                {"status": "Sold or withdrawn listings cannot be reopened."}
            )
        elif status == ListingStatus.SOLD and self.instance.status not in (
            ListingStatus.LISTED,
            ListingStatus.SOLD,
        ):
            raise serializers.ValidationError(
                {"status": "Only a LISTED item can be marked SOLD."}
            )

        if status == ListingStatus.LISTED:
            if item.lifecycle.lifecycle != ItemLifecycleChoices.OWNED:
                raise serializers.ValidationError(
                    {"status": "Only OWN wardrobe items can be listed."}
                )
            listing_url = attrs.get(
                "listing_url",
                self.instance.listing_url if self.instance is not None else "",
            )
            listed_at = attrs.get(
                "listed_at",
                self.instance.listed_at if self.instance is not None else None,
            )
            errors = {}
            if not listing_url:
                errors["listing_url"] = "A listed item must have a listing URL."
            if listed_at is None:
                errors["listed_at"] = "A listed item must have a listed timestamp."
            if errors:
                raise serializers.ValidationError(errors)

            platform = attrs.get(
                "platform",
                self.instance.platform if self.instance is not None else None,
            )
            active_listings = WardrobeApparelListing.objects.filter(
                wardrobe_item=item,
                platform=platform,
                status=ListingStatus.LISTED,
            )
            if self.instance is not None:
                active_listings = active_listings.exclude(pk=self.instance.pk)
            if platform is not None and active_listings.exists():
                raise serializers.ValidationError(
                    {"status": "This item already has a LISTED entry for this platform."}
                )

        if status == ListingStatus.SOLD:
            transitioning_to_sold = (
                self.instance is not None
                and self.instance.status != ListingStatus.SOLD
            )
            if transitioning_to_sold:
                sold_at = attrs.get("sold_at")
                selling_price = attrs.get("selling_price")
            else:
                sold_at = attrs.get(
                    "sold_at",
                    self.instance.sold_at if self.instance is not None else None,
                )
                selling_price = attrs.get(
                    "selling_price",
                    self.instance.selling_price
                    if self.instance is not None
                    else None,
                )
            errors = {}
            if sold_at is None:
                errors["sold_at"] = "A sold listing must have a sold timestamp."
            if selling_price is None:
                errors["selling_price"] = "A sold listing must have a selling price."
            if errors:
                raise serializers.ValidationError(errors)

        return attrs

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
            "created_at",
            "updated_at",
        ]
