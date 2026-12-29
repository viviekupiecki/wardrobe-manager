from django.http import HttpResponse
from rest_framework import viewsets
from .models import Category, WardrobeItem, Owner, ItemLifecycle
from .serializers import CategorySerializer, WardrobeItemSerializer, OwnerSerializer, ItemLifecycleSerializer

class CategoryViewSet(viewsets.ModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    
class WardrobeItemViewSet(viewsets.ModelViewSet):
    queryset = WardrobeItem.objects.all()
    serializer_class = WardrobeItemSerializer
    
class OwnerViewSet(viewsets.ModelViewSet):
    queryset = Owner.objects.all()
    serializer_class = OwnerSerializer
    
class ItemLifecycleViewSet(viewsets.ModelViewSet):
    queryset = ItemLifecycle.objects.all()
    serializer_class = ItemLifecycleSerializer