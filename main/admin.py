
from django.contrib import admin
from .models import Category, Product, ProductDescription, ProductImage, ProductComment, Brand


class ProductImageInline(admin.TabularInline):
    model = ProductImage
    extra = 3
    max_num = 8


class ProductCommentInline(admin.TabularInline):
    model = ProductComment
    readonly_fields = ['user', 'created_at']
    extra = 2


class ProductAdmin(admin.ModelAdmin):
    inlines = [ProductImageInline]


admin.site.register(Category)
admin.site.register(Product, ProductAdmin)
admin.site.register(ProductDescription)
admin.site.register(ProductImage)
admin.site.register(ProductComment)
admin.site.register(Brand)
