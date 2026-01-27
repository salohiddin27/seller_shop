from django.db import models
from django_filters.rest_framework import DjangoFilterBackend
from drf_spectacular.utils import extend_schema, extend_schema_view
from rest_framework import viewsets, permissions
from rest_framework.decorators import action
from rest_framework.filters import SearchFilter
from rest_framework.response import Response

from .models import Category, Product, ProductComment, Brand, Cart, CartItem
from .serializers import (
    CategoryProductDetailSerializer,
    CategoryProductSerializer,
    ProductSerializer,
    ProductDetailSerializer,
    ProductCommentSerializer,
    BrandSerializer, CartSerializer, CartItemSerializer
)


@extend_schema(
    summary="Category list",
    description="Returns all categories with pagination",
    tags=["Categories"]
)
class CategoryViewSet(viewsets.ModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategoryProductSerializer

    def get_serializer_class(self):
        if self.action == 'retrieve':
            return CategoryProductDetailSerializer
        return CategoryProductSerializer


@extend_schema(
    summary="Products",
    description=(
            "API for working with products.\n\n"
            "- Get a list of products\n"
            "- Filter by category\n"
            "- Search by name\n"
            "- View product details\n"
    ),
    tags=["Products"]
)
class ProductViewSet(viewsets.ModelViewSet):
    filter_backends = [SearchFilter, DjangoFilterBackend]
    filterset_fields = ['category']
    search_fields = ['title']

    def get_queryset(self):
        queryset = Product.objects.select_related(
            "category",
            "brand",
        )
        if self.action == 'retrieve':
            queryset.prefetch_related(
                "details",
                "images",
                "comments",
            ).annotate(
                avg_rating=models.Avg('comments__rating')
            )
        return queryset

    def get_serializer_class(self):
        if self.action == 'retrieve':
            return ProductDetailSerializer
        return ProductSerializer


@extend_schema(
    summary="Product comments",
    description="The person who purchased the product can write a review.",
    tags=["Comments"]

)
class ProductCommentViewSet(viewsets.ModelViewSet):
    queryset = ProductComment.objects.all()
    serializer_class = ProductCommentSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


@extend_schema_view(
    list=extend_schema(
        summary="Brands list",
        description="Returns all available brands",
    ),
    retrieve=extend_schema(
        summary="Brand details",
        description="Information about the selected brand"
    ),
)
@extend_schema(
    tags=["Brands"]
)
class BrandViewSet(viewsets.ModelViewSet):
    queryset = Brand.objects.select_related("name", "logo")
    serializer_class = BrandSerializer

    @action(detail=True, methods=['get'])
    @extend_schema(
        summary="Brand products",
        description="Returns all products belonging to the selected brand",
        responses=ProductSerializer(many=True)
    )
    def products(self, request, pk=None):
        brand = self.get_object()
        products = brand.products.select_related()
        serializer = ProductSerializer(products, many=True)
        return Response(serializer.data)


@extend_schema_view(
    list=extend_schema(
        summary="Cart list",
        description="Show all carts",
        responses=CartSerializer
    ),
    retrieve=extend_schema(
        summary="Cart detail",
        description="Show details of a specific cart item",
        responses=CartSerializer
    ),
    create=extend_schema(
        summary="Add item to cart",
        description="Add a product to the authenticated user's cart",
        request=CartItemSerializer,
        responses=CartItemSerializer
    ),
    destroy=extend_schema(
        summary="Remove item from cart",
        description="Delete a specific item from the cart",
        responses={200: "Item deleted", 404: "Item not found"}
    )
)
@extend_schema(
    tags=["Carts"]
)
class CartViewSet(viewsets.ViewSet):
    permission_classes = [permissions.IsAuthenticated]

    def list(self, request):
        cart, _ = Cart.objects.get_or_create(user=request.user)
        serializer = CartSerializer(cart)
        return Response(serializer.data)

    def create(self, request):
        serializer = CartItemSerializer(data=request.data, context={'request': request})
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

    def destroy(self, request, pk=None):
        cart, _ = Cart.objects.get_or_create(user=request.user)
        try:
            item = cart.items.get(pk=pk)
            item.delete()
            return Response({'detail': 'Item deleted'})
        except CartItem.DoesNotExist:
            return Response({'detail': 'Item not found'}, status=404)

    @action(detail=True, methods=['patch'])
    @extend_schema(
        summary="Update cart item quantity",
        description="Change quantity of a specific cart item. Quantity must be at least 1",
        request=CartItemSerializer,
        responses=CartItemSerializer

    )
    def update_quantity(self, request, pk=None):
        cart, _ = Cart.objects.get_or_create(user=request.user)
        try:
            item = cart.items.get(pk=pk)
            quantity = request.data.get('quantity')
            if quantity is None or int(quantity) < 1:
                return Response({'detail': 'Quantity must be at least 1'}, status=404)
            item.quantity = int(quantity)
            item.save()
            return Response(CartItemSerializer(item).data)
        except CartItem.DoesNotExist:
            return Response({'detail': 'Item not found'}, status=404)

