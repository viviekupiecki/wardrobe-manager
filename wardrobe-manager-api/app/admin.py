from django.contrib import admin
from .models import Category, Owner, WardrobeItem

# Register your models here.
admin.site.register(Category)
admin.site.register(Owner)
admin.site.register(WardrobeItem)
