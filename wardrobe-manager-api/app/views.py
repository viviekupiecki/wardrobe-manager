from rest_framework import generics, viewsets
from rest_framework.exceptions import PermissionDenied, ValidationError
from rest_framework.permissions import AllowAny

from .models import (
    Category,
    ItemLifecycle,
    Owner,
    Platform,
    WardrobeApparelListing,
    WardrobeItem,
)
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


class OwnerViewSet(viewsets.ModelViewSet):
    queryset = Owner.objects.all()
    serializer_class = OwnerSerializer
    permission_classes = [IsAdmin]


class PlatformViewSet(viewsets.ModelViewSet):
    queryset = Platform.objects.all()
    serializer_class = PlatformSerializer
    permission_classes = [IsAdminOrReadOnly]


class ItemLifecycleViewSet(viewsets.ModelViewSet):
    queryset = ItemLifecycle.objects.all()
    serializer_class = ItemLifecycleSerializer
    permission_classes = [IsAdminOrReadOnly]


class WardrobeApparelListingViewSet(OwnerScopedViewSetMixin, viewsets.ModelViewSet):
    require_owned_wardrobe_item = True
    queryset = WardrobeApparelListing.objects.select_related(
        "owner", "platform", "wardrobe_item"
    )
    serializer_class = WardrobeApparelListingSerializer
