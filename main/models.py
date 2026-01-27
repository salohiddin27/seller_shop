from django.contrib.auth.models import User
from django.db import models
from rest_framework.exceptions import ValidationError


class Category(models.Model):
    title = models.CharField(max_length=100)

    def __str__(self):
        return self.title


class Brand(models.Model):
    name = models.CharField(max_length=100)
    logo = models.ImageField(upload_to='brands/', null=True, blank=True)

    def __str__(self):
        return self.name


class Product(models.Model):
    title = models.CharField(max_length=512, null=True)
    description = models.TextField()
    main_price = models.FloatField()
    in_stock = models.BooleanField(default=True)
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='products')
    brand = models.ForeignKey(Brand, on_delete=models.CASCADE, null=True, blank=True, related_name='products')

    @property
    def mai_price(self):
        return round(self.main_price / 12, 2)

    def __str__(self):
        return self.title


class ProductDescription(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='details')
    key = models.CharField(max_length=350)
    value = models.TextField()

    def __str__(self):
        return f"{self.key}: {self.value}"


class ProductImage(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='images')
    image = models.FileField(upload_to='products/')
    max_images = 8

    def clean(self):
        if self.product and self.product.id:
            if self.product.images.count() >= self.max_images:
                raise ValidationError(f"Bir productga faqat {self.max_images} tagacha rasm qo'shish mumkin.")


class ProductComment(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='comments')
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    text = models.TextField()
    rating = models.IntegerField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        if self.rating is not None and not (1 <= self.rating <= 5):
            raise ValidationError("Rating 1 dan 5 gacha bo'lishi kerak.")
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.user} {self.product.title} ({self.rating})"

class Order(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    is_paid = models.BooleanField(default=False)


class Cart(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='cart')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} cart"

    @property
    def total_price(self):
        items = self.items.all()
        return sum([item.total_price for item in items])


class CartItem(models.Model):
    cart = models.ForeignKey(Cart, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)

    class Meta:
        unique_together = ['cart', 'product']

    @property
    def total_price(self):
        return self.product.main_price * self.quantity

    def __str__(self):
        return f"{self.product.title} X {self.quantity}"
