from rest_framework import generics, viewsets
from rest_framework.exceptions import PermissionDenied, ValidationError
from rest_framework.permissions import AllowAny
from django.db import transaction
from django.utils import timezone

from .models import (
    Category,
    ItemLifecycle,
    Owner,
    Platform,
    WardrobeApparelListing,
    WardrobeItem,
)
from .constants import ApparelListingLifecycle as ListingStatus
from .constants import ItemLifecycle as ItemLifecycleChoices
from .permissions import IsAdmin, IsAdminOrReadOnly, is_admin_user
from .serializers import (
    CategorySerializer,
    ItemLifecycleSerializer,
    OwnerSerializer,
    PlatformSerializer,
    RegistrationSerializer,
    WardrobeApparelListingSerializer,
    WardrobeItemSerializer,
)


class RegisterView(generics.CreateAPIView):
    serializer_class = RegistrationSerializer
    permission_classes = [AllowAny]


class OwnerScopedViewSetMixin:
    require_owned_wardrobe_item = False

    def get_queryset(self):
        queryset = super().get_queryset()
        if is_admin_user(self.request.user):
            return queryset
        filters = {"owner__user": self.request.user}
        if self.require_owned_wardrobe_item:
            filters["wardrobe_item__owner__user"] = self.request.user
        return queryset.filter(**filters)

    def perform_create(self, serializer):
        if is_admin_user(self.request.user):
            if "owner" not in serializer.validated_data:
                raise ValidationError({"owner_id": "This field is required."})
            serializer.save()
            return

        owner = Owner.objects.filter(user=self.request.user).first()
        if owner is None:
            raise PermissionDenied("Your account is not linked to an owner.")
        serializer.save(owner=owner)


class CategoryViewSet(viewsets.ModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [IsAdminOrReadOnly]


class WardrobeItemViewSet(OwnerScopedViewSetMixin, viewsets.ModelViewSet):
    queryset = WardrobeItem.objects.select_related(
        "owner", "category", "lifecycle"
    ).prefetch_related("seasons")
    serializer_class = WardrobeItemSerializer

    @transaction.atomic
    def perform_update(self, serializer):
        item = WardrobeItem.objects.select_for_update().get(pk=serializer.instance.pk)
        lifecycle = serializer.validated_data.get("lifecycle", item.lifecycle)
        if (
            lifecycle.lifecycle != ItemLifecycleChoices.OWNED
            and item.wardrobe_apparel_listings.filter(
                status=ListingStatus.LISTED
            ).exists()
        ):
            raise ValidationError(
                {
                    "lifecycle_id": (
                        "Withdraw or sell active listings before changing the "
                        "item lifecycle."
                    )
                }
            )
        serializer.save()

    def perform_destroy(self, instance):
        if instance.wardrobe_apparel_listings.exists():
            raise ValidationError(
                "Wardrobe items with listing history cannot be deleted."
            )
        instance.delete()


class OwnerViewSet(viewsets.ModelViewSet):
    queryset = Owner.objects.all()
    serializer_class = OwnerSerializer
    permission_classes = [IsAdmin]


class PlatformViewSet(viewsets.ModelViewSet):
    queryset = Platform.objects.all().order_by("name").values()
    serializer_class = PlatformSerializer
    permission_classes = [IsAdminOrReadOnly]


class ItemLifecycleViewSet(viewsets.ModelViewSet):
    queryset = ItemLifecycle.objects.all().order_by("lifecycle").values()
    serializer_class = ItemLifecycleSerializer
    permission_classes = [IsAdminOrReadOnly]


class WardrobeApparelListingViewSet(OwnerScopedViewSetMixin, viewsets.ModelViewSet):
    require_owned_wardrobe_item = True
    queryset = WardrobeApparelListing.objects.select_related(
        "owner", "platform", "wardrobe_item"
    )
    serializer_class = WardrobeApparelListingSerializer

    @transaction.atomic
    def perform_create(self, serializer):
        item = (
            WardrobeItem.objects.select_for_update()
            .select_related("owner", "lifecycle")
            .get(pk=serializer.validated_data["wardrobe_item"].pk)
        )
        if item.lifecycle.lifecycle != ItemLifecycleChoices.OWNED:
            raise ValidationError(
                {"wardrobe_item_id": "Only OWNED wardrobe items can be listed."}
            )
        if (
            not is_admin_user(self.request.user)
            and item.owner.user_id != self.request.user.pk
        ):
            raise PermissionDenied(
                "You can only create listings for your own wardrobe items."
            )
        serializer.save(wardrobe_item=item, owner=item.owner)

    @transaction.atomic
    def perform_update(self, serializer):
        item = WardrobeItem.objects.select_for_update().get(
            pk=serializer.instance.wardrobe_item_id
        )
        listing = serializer.save()
        if listing.status != ListingStatus.SOLD:
            return

        sold_lifecycle, _ = ItemLifecycle.objects.get_or_create(
            lifecycle=ItemLifecycleChoices.SOLD
        )
        if item.lifecycle_id != sold_lifecycle.pk:
            item.lifecycle = sold_lifecycle
            item.save(update_fields=["lifecycle", "updated_at"])

        WardrobeApparelListing.objects.filter(
            wardrobe_item=item,
            status=ListingStatus.LISTED,
        ).exclude(pk=listing.pk).update(
            status=ListingStatus.WITHDRAWN,
            updated_at=timezone.now(),
        )

    def perform_destroy(self, instance):
        if instance.status == ListingStatus.SOLD:
            raise ValidationError("Sold listings cannot be deleted.")
        instance.delete()
