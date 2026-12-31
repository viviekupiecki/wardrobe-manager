from django.contrib import admin
from .models import Category, Owner, Platform, WardrobeItem

# Register your models here.
admin.site.register(Category)
admin.site.register(Owner)
admin.site.register(Platform)
admin.site.register(WardrobeItem)
