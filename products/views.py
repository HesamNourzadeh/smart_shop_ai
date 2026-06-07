from django.shortcuts import render, get_object_or_404
from .models import Product, UserProductInteraction
from recommendation_ai.recommendation import (
    get_recommendations
)
from django.db.models import Q
from .models import (
    Product,
    Category
)


def product_list(request):

    query = request.GET.get('q')

    category_id = request.GET.get(
        'category'
    )

    products = Product.objects.all()

    categories = Category.objects.all()

    # Search
    if query:

        products = products.filter(
            Q(name__icontains=query) |
            Q(description__icontains=query)
        )

    # Category Filter
    if category_id:

        products = products.filter(
            category_id=category_id
        )

    return render(
        request,
        'products/product_list.html',
        {
            'products': products,
            'categories': categories
        }
    )

def product_detail(request, product_id):

    product = get_object_or_404(
        Product,
        id=product_id
    )

    # ذخیره رفتار کاربر
    if request.user.is_authenticated:

        UserProductInteraction.objects.create(
            user=request.user,
            product=product,
            interaction_type='view'
        )

    recommended_products = []

    if request.user.is_authenticated:
      recommended_products = get_recommendations(
        request.user
    )

    return render(
    request,
    'products/product_detail.html',
    {
        'product': product,
        'recommended_products': recommended_products
    }
)