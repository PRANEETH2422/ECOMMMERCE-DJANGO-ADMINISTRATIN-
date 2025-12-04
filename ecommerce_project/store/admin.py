from django.contrib import admin
from django.utils.html import format_html
from .models import Category, Product, Order, OrderItem, Cart

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'description', 'product_count']
    search_fields = ['name']
    list_per_page = 20
    
    def product_count(self, obj):
        return obj.product_set.count()
    product_count.short_description = 'Number of Products'

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ['name', 'category', 'price', 'stock_quantity', 'created_at', 'image_preview']
    list_filter = ['category', 'created_at']
    search_fields = ['name', 'description']
    list_editable = ['price', 'stock_quantity']
    list_per_page = 20
    
    def image_preview(self, obj):
        if obj.image:
            return format_html('<img src="{}" width="50" height="50" style="object-fit: cover;" />', obj.image.url)
        return "No Image"
    image_preview.short_description = 'Image'

class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ['product', 'quantity', 'price']
    can_delete = False
    
    def has_add_permission(self, request, obj=None):
        return False

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ['id', 'user', 'total_amount', 'status', 'payment_status', 'created_at', 'action_buttons']
    list_filter = ['status', 'payment_status', 'created_at']
    search_fields = ['user__username', 'id']
    readonly_fields = ['created_at', 'updated_at']
    inlines = [OrderItemInline]
    list_per_page = 20
    actions = ['mark_as_processing', 'mark_as_shipped', 'mark_as_delivered']
    
    def action_buttons(self, obj):
        return format_html(
            '<a href="/admin/store/order/{}/change/" class="button">Edit</a>',
            obj.id
        )
    action_buttons.short_description = 'Actions'
    
    def mark_as_processing(self, request, queryset):
        queryset.update(status='processing')
    mark_as_processing.short_description = "Mark selected orders as Processing"
    
    def mark_as_shipped(self, request, queryset):
        queryset.update(status='shipped')
    mark_as_shipped.short_description = "Mark selected orders as Shipped"
    
    def mark_as_delivered(self, request, queryset):
        queryset.update(status='delivered')
        queryset.update(payment_status=True)
    mark_as_delivered.short_description = "Mark selected orders as Delivered"

@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    list_display = ['order', 'product', 'quantity', 'price', 'total_price']
    list_filter = ['order__status']
    search_fields = ['product__name', 'order__id']
    list_per_page = 20
    
    def total_price(self, obj):
        return obj.quantity * obj.price
    total_price.short_description = 'Total Price'

@admin.register(Cart)
class CartAdmin(admin.ModelAdmin):
    list_display = ['user', 'product', 'quantity', 'created_at']
    list_filter = ['created_at']
    search_fields = ['user__username', 'product__name']
    list_per_page = 20


admin.site.site_header = "Ecommerce Store Administration"
admin.site.site_title = "Ecommerce Admin"
admin.site.index_title = "Welcome to Ecommerce Store Admin"