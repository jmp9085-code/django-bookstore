from django.contrib import admin
from .models import Book, Order, OrderItem

# Register your models here.
class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ['id', 'user', 'total_price', 'created_at', 'is_paid']
    list_filter = ['is_paid', 'created_at']
    inlines = [OrderItemInline]

admin.site.register(Book)