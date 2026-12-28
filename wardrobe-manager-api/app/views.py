from django.http import HttpResponse
from rest_framework import viewsets
from .models import Category, WardrobeItem
from .serializers import CategorySerializer, WardrobeItemSerializer

class CategoryViewSet(viewsets.ModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    
class WardrobeItemViewSet(viewsets.ModelViewSet):
    queryset = WardrobeItem.objects.all()
    serializer_class = WardrobeItemSerializer