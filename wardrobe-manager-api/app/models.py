from django.db import models
from django.conf import settings
from django.core.validators import MinValueValidator
from django_enum import EnumField
from .constants import ApparelListingLifecycle, Gender, Size, ItemLifecycle
from decimal import Decimal


class Category(models.Model):
    name = models.CharField(max_length=255)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name

    class Meta:
        db_table = "categories"

class Owner(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="wardrobe_owner",
    )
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
        db_table = "owners"
        permissions = [
            ("is_admin", "Can administer wardrobe data"),
        ]


class ItemLifecycle(models.Model):
    lifecycle = EnumField(
        ItemLifecycle,
        default=ItemLifecycle.OWNED,
        unique=True,
    )
    diplay_name = models.CharField(max_length=100, null=True)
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
    seasons = models.ManyToManyField(
        "Season",
        through="WardrobeItemSeason",
        related_name="wardrobe_items",
        blank=True,
    )
    brand = models.CharField(max_length=200)
    material = models.CharField(max_length=100)  # maybe we have this as an enum
    primary_color = models.CharField(max_length=100)
    gender = EnumField(Gender, default=Gender.WOMENS)
    size = EnumField(Size, default=Size.MD)  # I'm typically a medium
    link = models.URLField(max_length=255, blank=True, default="")
    image = models.ImageField(blank=True, null=True)
    notes = models.TextField(blank=True, null=True)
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


class Season(models.Model):
    name = models.CharField(max_length=255, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name

    class Meta:
        db_table = "seasons"


class WardrobeItemSeason(models.Model):
    wardrobe_item = models.ForeignKey(WardrobeItem, on_delete=models.CASCADE)
    season = models.ForeignKey(Season, on_delete=models.CASCADE)

    class Meta:
        db_table = "wardrobe_item_seasons"
        constraints = [
            models.UniqueConstraint(
                fields=["wardrobe_item", "season"],
                name="unique_wardrobe_item_season",
            )
        ]


class Platform(models.Model):
    name = models.CharField(max_length=255)
    url = models.URLField(max_length=255, blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "platforms"


class WardrobeApparelListing(models.Model):
    # One-to-many: a wardrobe item can have many listings; a listing belongs to a wardrobe item
    wardrobe_item = models.ForeignKey(
        WardrobeItem, on_delete=models.PROTECT, related_name="wardrobe_apparel_listings"
    )
    # Many listings can belong to one platform; a platform can have many listings
    platform = models.ForeignKey(
        Platform, on_delete=models.PROTECT, related_name="wardrobe_apparel_listings"
    )
    status = models.CharField(
        max_length=255,
        choices=ApparelListingLifecycle.choices,
        default=ApparelListingLifecycle.DRAFT,
    )
    listing_url = models.URLField(max_length=255, blank=True, default="")
    listed_at = models.DateTimeField(null=True)
    asking_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.00"))],
    )

    sold_at = models.DateTimeField(null=True)

    selling_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=Decimal("0.00"),
        validators=[MinValueValidator(Decimal("0.00"))],
    )
    currency = models.CharField(max_length=3)
    # a listing belongs to one owner; an owner can have many listings
    owner = models.ForeignKey(
        Owner, on_delete=models.CASCADE, related_name="wardrobe_apparel_listings"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "wardrobe_apparel_listings"
        constraints = [
            models.CheckConstraint(
                condition=models.Q(status__in=ApparelListingLifecycle.values),
                name="wardrobe_listing_status_valid",
            ),
            models.CheckConstraint(
                condition=models.Q(asking_price__gte=0),
                name="wardrobe_listing_asking_price_nonnegative",
            ),
            models.CheckConstraint(
                condition=models.Q(selling_price__gte=0),
                name="wardrobe_listing_selling_price_nonnegative",
            ),
            models.UniqueConstraint(
                fields=["wardrobe_item", "platform"],
                condition=models.Q(status=ApparelListingLifecycle.LISTED),
                name="unique_listed_item_per_platform",
            ),
        ]
