from django.urls import path, include
from .views import CategoryViewSet, WardrobeItemViewSet, OwnerViewSet, ItemLifecycleViewSet
from rest_framework.routers import DefaultRouter

router = DefaultRouter()
router.register(r'categories', CategoryViewSet)
router.register(r'wardrobe-items', WardrobeItemViewSet)
router.register(r'owners', OwnerViewSet)
router.register(r'wardrobe-item-lifecycles', ItemLifecycleViewSet)
urlpatterns = [
    path('', include(router.urls)),
]