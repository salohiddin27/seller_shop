from django.urls import path, include
from rest_framework.routers import DefaultRouter

from .views import ProductViewSet, CategoryViewSet, ProductCommentViewSet, BrandViewSet

router = DefaultRouter()

router.register('category', CategoryViewSet)
router.register('products', ProductViewSet)
router.register('comments', ProductCommentViewSet)
router.register('brands', BrandViewSet)
router.register('cart', CategoryViewSet, basename='cart')

urlpatterns = [
    path('', include(router.urls)),
]
