from rest_framework import serializers

from .models import (Category, Product, ProductDescription,
                     ProductImage, ProductComment, Brand,
                     Order, CartItem, Cart)


class CategoryProductSerializer(serializers.ModelSerializer):
    price = serializers.ReadOnlyField()

    class Meta:
        model = Product
        fields = ["id", "title", 'price']


class CategoryProductDetailSerializer(serializers.ModelSerializer):
    products = CategoryProductSerializer(many=True, read_only=True)

    class Meta:
        model = Category
        fields = ['id', 'title', 'products']


class ProductDescriptionSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductDescription
        fields = ['id', 'key', 'value']


class ProductImageSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductImage
        fields = ['id', 'image', 'product']

    def validate(self, attrs):
        product = attrs.get('product')
        if product and product.images.count() > ProductImage.max_images:
            raise serializers.ValidationError("Bir productga 8 tagacha rasm qo'shish mumkin.")
        return attrs


class ProductCommentSerializer(serializers.ModelSerializer):
    user = serializers.StringRelatedField(read_only=True)
    product = serializers.PrimaryKeyRelatedField(queryset=Product.objects.all())

    class Meta:
        model = ProductComment
        fields = ['id', 'user', 'product', 'text', 'rating', 'created_at']

    def validate_rating(self, value):
        if value is not None and not (1 <= value <= 5):
            raise serializers.ValidationError("Rating 1 dan 5 gacha bo'lishi kerak.")
        return value

    def validate(self, attrs):
        user = self.context['request'].user
        product = attrs.get('product')

        has_bought = Order.objects.filter(
            user=user,
            product=product,
            is_paid=True
        ).exists()
        if not has_bought:
            raise serializers.ValidationError("Sotib olmagan user sharh yoza olmaydi.")
        return attrs


class BrandSerializer(serializers.ModelSerializer):
    class Meta:
        model = Brand
        fields = ['id', 'name', 'logo']


class ProductDetailSerializer(serializers.ModelSerializer):
    details = ProductDescriptionSerializer(many=True, read_only=True)
    images = ProductImageSerializer(many=True, read_only=True)
    comments = ProductCommentSerializer(many=True, read_only=True)
    avg_rating = serializers.SerializerMethodField()
    brand = BrandSerializer(read_only=True)
    price = serializers.ReadOnlyField()

    class Meta:
        model = Product
        fields = ['id', 'title', 'description', 'main_price',
                  'price', 'in_stock', 'details', 'images', 'comments',
                  'avg_rating', 'brand']

    def get_avg_rating(self, obj):
        comments = obj.comments.all()
        if not comments.exists():
            return None
        return round(sum([c.rating for c in comments if c.rating is not None]) / comments.count())


class ProductSerializer(serializers.ModelSerializer):
    price = serializers.ReadOnlyField()

    class Meta:
        model = Product
        fields = ['id', 'title', 'price']


################################################################

class CartItemSerializer(serializers.ModelSerializer):
    product = ProductSerializer(read_only=True)
    product_id = serializers.PrimaryKeyRelatedField(queryset=Product.objects.all(), write_only=True)

    class Meta:
        model = CartItem
        fields = ['id', 'product', 'product_id', 'quantity', 'total_price']

    def create(self, validated_date):
        user = self.context['request'].user
        product = validated_date.pop('product_id')
        cart, _ = Cart.objects.get_or_create(user=user)
        item, created = CartItem.objects.get_or_create(cart=cart, product=product)
        if not created:
            item.quantity += validated_date.get('quantity', 1)
            item.save()
        return item


class CartSerializer(serializers.ModelSerializer):
    items = CartItemSerializer(many=True, read_only=True)
    total_price = serializers.ReadOnlyField()

    class Meta:
        model = Cart
        fields = ['id', 'user', 'items', 'total_price']
