from django.shortcuts import (
    redirect
)

from django.contrib.auth.decorators import login_required

from .models import (
    Order,
    OrderItem
)

from cart.models import CartItem


@login_required
def checkout(request):

    cart_items = CartItem.objects.filter(
        user=request.user
    )

    if not cart_items.exists():
        return redirect('cart')

    total_price = sum(
        item.total_price()
        for item in cart_items
    )

    order = Order.objects.create(
        user=request.user,
        total_price=total_price
    )

    for item in cart_items:

        OrderItem.objects.create(
            order=order,
            product=item.product,
            quantity=item.quantity,
            price=item.product.price
        )

    cart_items.delete()

    return redirect('cart')