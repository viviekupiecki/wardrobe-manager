from django.urls import path, include
from app import views
from rest_framework.routers import DefaultRouter

router = DefaultRouter()
router.register(r'categories', views.CategoryViewSet, basename="category")
router.register(r'wardrobe-items', views.WardrobeItemViewSet, basename="wardrobe-item")
router.register(r'owners', views.OwnerViewSet)
router.register(r'wardrobe-item-lifecycles', views.ItemLifecycleViewSet)
urlpatterns = [
    path('', include(router.urls)),
]