from django.urls import path, include
from app import views
from rest_framework.routers import DefaultRouter

router = DefaultRouter()
router.register(r'categories', views.CategoryViewSet, basename="category")
router.register(r'wardrobe-items', views.WardrobeItemViewSet, basename="wardrobe-item")
router.register(r'owners', views.OwnerViewSet, basename="owner")
router.register(r'platforms', views.PlatformViewSet, basename="platform")
router.register(r'wardrobe-item-lifecycles', views.ItemLifecycleViewSet, basename="wardrobe-item-lifecycle")
router.register(
    r'wardrobe-apparel-listings',
    views.WardrobeApparelListingViewSet,
    basename="wardrobe-apparel-listing",
)
urlpatterns = [
    path('register/', views.RegisterView.as_view(), name="register"),
    path('', include(router.urls)),
]