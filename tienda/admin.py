from django.contrib import admin
from .models import Producto, ProductoImagen, Orden

class ProductoImagenInline(admin.TabularInline):
    model = ProductoImagen
    extra = 2

class ProductoAdmin(admin.ModelAdmin):
    inlines = [ProductoImagenInline]

admin.site.register(Producto, ProductoAdmin)
admin.site.register(Orden)