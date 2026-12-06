
from django.contrib import admin
from .models import Category, Product, Order, OrderItem


# =========================================================
# 01. CATEGORY ADMIN
# =========================================================

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):

    list_display = (
        "name",
        "slug",
        "is_active",
        "created_at",
    )

    list_filter = (
        "is_active",
        "created_at",
    )

    search_fields = (
        "name",
        "description",
    )

    prepopulated_fields = {
        "slug": ("name",),
    }

    list_editable = (
        "is_active",
    )


# =========================================================
# 02. PRODUCT ADMIN
# =========================================================

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):

    list_display = (
        "name",
        "category",
        "gender",
        "price",
        "stock",
        "is_active",
        "is_new",
        "is_bestseller",
    )

    list_filter = (
        "category",
        "gender",
        "is_active",
        "is_new",
        "is_bestseller",
    )

    search_fields = (
        "name",
        "description",
        "category__name",
    )

    prepopulated_fields = {
        "slug": ("name",),
    }

    list_editable = (
        "price",
        "stock",
        "is_active",
        "is_new",
        "is_bestseller",
    )

    readonly_fields = (
        "created_at",
        "updated_at",
    )

    fieldsets = (
        (
            "Product Information",
            {
                "fields": (
                    "name",
                    "slug",
                    "category",
                    "gender",
                    "description",
                )
            }
        ),
        (
            "Pricing & Inventory",
            {
                "fields": (
                    "price",
                    "old_price",
                    "stock",
                )
            }
        ),
        (
            "Product Image",
            {
                "fields": (
                    "image",
                )
            }
        ),
        (
            "Product Status",
            {
                "fields": (
                    "is_active",
                    "is_new",
                    "is_bestseller",
                )
            }
        ),
        (
            "Dates",
            {
                "fields": (
                    "created_at",
                    "updated_at",
                )
            }
        ),
    )


# =========================================================
# 03. ORDER ITEM INLINE
# =========================================================

class OrderItemInline(admin.TabularInline):

    model = OrderItem

    extra = 0

    readonly_fields = (
        "product",
        "product_name",
        "price",
        "quantity",
    )

    can_delete = False

    def has_add_permission(self, request, obj=None):
        return False


# =========================================================
# 04. ORDER ADMIN
# =========================================================

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):

    list_display = (
        "id",
        "customer_name",
        "email",
        "phone",
        "status",
        "get_total_price",
        "created_at",
    )

    list_filter = (
        "status",
        "created_at",
    )

    search_fields = (
        "customer_name",
        "email",
        "phone",
        "city",
    )

    readonly_fields = (
        "created_at",
        "updated_at",
    )

    inlines = (
        OrderItemInline,
    )

    list_editable = (
        "status",
    )

    fieldsets = (
        (
            "Customer Information",
            {
                "fields": (
                    "customer_name",
                    "email",
                    "phone",
                )
            }
        ),
        (
            "Delivery Information",
            {
                "fields": (
                    "address",
                    "city",
                    "postal_code",
                )
            }
        ),
        (
            "Order Status",
            {
                "fields": (
                    "status",
                )
            }
        ),
        (
            "Dates",
            {
                "fields": (
                    "created_at",
                    "updated_at",
                )
            }
        ),
    )

    @admin.display(description="Total")
    def get_total_price(self, obj):
        return f"${obj.total_price:.2f}"
