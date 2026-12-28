from django.urls import path, include
from . import views
from .views import CategoryViewSet, WardrobeItemViewSet
from rest_framework.routers import DefaultRouter

router = DefaultRouter()
router.register(r'categories', CategoryViewSet)
router.register(r'wardrobe-items', WardrobeItemViewSet)

urlpatterns = [
    path('', include(router.urls)),
]