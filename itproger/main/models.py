from decimal import Decimal
from django.db import models
from django.utils.text import slugify


# =========================================================
# 01. PRODUCT CATEGORY
# =========================================================

class Category(models.Model):

    name = models.CharField(
        max_length=100,
        unique=True,
        verbose_name="Category name"
    )

    slug = models.SlugField(
        max_length=120,
        unique=True,
        blank=True
    )

    description = models.TextField(
        blank=True,
        verbose_name="Description"
    )

    image = models.ImageField(
        upload_to="categories/",
        blank=True,
        null=True,
        verbose_name="Category image"
    )

    is_active = models.BooleanField(
        default=True,
        verbose_name="Active"
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    class Meta:
        verbose_name = "Category"
        verbose_name_plural = "Categories"
        ordering = ["name"]

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)

        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


# =========================================================
# 02. PRODUCT
# =========================================================

class Product(models.Model):

    class Gender(models.TextChoices):
        WOMEN = "women", "Women"
        MEN = "men", "Men"
        UNISEX = "unisex", "Unisex"

    category = models.ForeignKey(
        Category,
        on_delete=models.PROTECT,
        related_name="products",
        verbose_name="Category"
    )

    name = models.CharField(
        max_length=200,
        verbose_name="Product name"
    )

    slug = models.SlugField(
        max_length=220,
        unique=True,
        blank=True
    )

    description = models.TextField(
        blank=True,
        verbose_name="Description"
    )

    price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        verbose_name="Price"
    )

    old_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        blank=True,
        null=True,
        verbose_name="Old price"
    )

    gender = models.CharField(
        max_length=10,
        choices=Gender.choices,
        default=Gender.UNISEX,
        verbose_name="Collection"
    )

    image = models.ImageField(
        upload_to="products/",
        blank=True,
        null=True,
        verbose_name="Main image"
    )

    is_active = models.BooleanField(
        default=True,
        verbose_name="Available"
    )

    is_new = models.BooleanField(
        default=False,
        verbose_name="New arrival"
    )

    is_bestseller = models.BooleanField(
        default=False,
        verbose_name="Best seller"
    )

    stock = models.PositiveIntegerField(
        default=0,
        verbose_name="Stock quantity"
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    class Meta:
        verbose_name = "Product"
        verbose_name_plural = "Products"
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["is_active", "gender"]),
            models.Index(fields=["price"]),
        ]

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)

        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


# =========================================================
# 03. ORDER
# =========================================================

class Order(models.Model):

    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        CONFIRMED = "confirmed", "Confirmed"
        PROCESSING = "processing", "Processing"
        SHIPPED = "shipped", "Shipped"
        DELIVERED = "delivered", "Delivered"
        CANCELLED = "cancelled", "Cancelled"

    customer_name = models.CharField(
        max_length=150,
        verbose_name="Customer name"
    )

    email = models.EmailField(
        verbose_name="Email"
    )

    phone = models.CharField(
        max_length=30,
        verbose_name="Phone"
    )

    address = models.CharField(
        max_length=255,
        verbose_name="Delivery address"
    )

    city = models.CharField(
        max_length=100,
        verbose_name="City"
    )

    postal_code = models.CharField(
        max_length=20,
        blank=True,
        verbose_name="Postal code"
    )

    shipping_cost = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        default=Decimal("5.00"),
        verbose_name="Shipping cost"
    )

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING,
        verbose_name="Order status"
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    class Meta:
        verbose_name = "Order"
        verbose_name_plural = "Orders"
        ordering = ["-created_at"]


    @property
    def total_price(self):
        items_total = sum(
            (
                item.price * item.quantity
                for item in self.items.all()
            ),
            Decimal("0.00")
        )

        return items_total + self.shipping_cost
    def __str__(self):
        return f"Order #{self.pk} — {self.customer_name}"


# =========================================================
# 04. ORDER ITEM
# =========================================================

class OrderItem(models.Model):

    order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE,
        related_name="items",
        verbose_name="Order"
    )

    product = models.ForeignKey(
        Product,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="order_items",
        verbose_name="Product"
    )

    product_name = models.CharField(
        max_length=200,
        verbose_name="Product name at purchase"
    )

    price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        verbose_name="Purchase price"
    )

    quantity = models.PositiveIntegerField(
        default=1,
        verbose_name="Quantity"
    )

    class Meta:
        verbose_name = "Order item"
        verbose_name_plural = "Order items"

    def __str__(self):
        return f"{self.product_name} × {self.quantity}"
