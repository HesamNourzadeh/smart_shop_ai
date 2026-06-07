from django.shortcuts import render
from django.contrib.auth.models import User
from django.db.models import (
    Count,
    Sum
)

from products.models import (
    Product,
    UserProductInteraction
)

from orders.models import (
    OrderItem,
    Order
)

from django.http import HttpResponse
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer
)
from reportlab.lib import styles
from io import BytesIO
from datetime import datetime
def dashboard_view(request):

    total_users = User.objects.count()

    total_products = Product.objects.count()

    total_orders = Order.objects.count()

    total_sales = (
        Order.objects.aggregate(
            Sum('total_price')
        )['total_price__sum']
        or 0
    )

    most_viewed = (
        UserProductInteraction.objects
        .values('product__name')
        .annotate(count=Count('id'))
        .order_by('-count')
        .first()
    )

    best_selling = (
        OrderItem.objects
        .values('product__name')
        .annotate(total=Count('id'))
        .order_by('-total')
        .first()
    )

    # Product Views Chart
    product_views = (
        UserProductInteraction.objects
        .values('product__name')
        .annotate(count=Count('id'))
        .order_by('-count')
    )

    view_labels = [
        item['product__name']
        for item in product_views
    ]

    view_counts = [
        item['count']
        for item in product_views
    ]

    return render(
        request,
        'dashboard/dashboard.html',
        {
            'total_users': total_users,
            'total_products': total_products,
            'total_orders': total_orders,
            'total_sales': total_sales,
            'most_viewed': most_viewed,
            'best_selling': best_selling,
            'view_labels': view_labels,
            'view_counts': view_counts
        }
    )

def export_report_pdf(request):

    buffer = BytesIO()

    doc = SimpleDocTemplate(buffer)

    style = styles.getSampleStyleSheet()

    story = []

    total_users = User.objects.count()
    total_products = Product.objects.count()
    total_orders = Order.objects.count()

    total_sales = (
        Order.objects.aggregate(
            Sum('total_price')
        )['total_price__sum']
        or 0
    )

    most_viewed = (
        UserProductInteraction.objects
        .values('product__name')
        .annotate(count=Count('id'))
        .order_by('-count')
        .first()
    )

    best_selling = (
        OrderItem.objects
        .values('product__name')
        .annotate(total=Count('id'))
        .order_by('-total')
        .first()
    )

    story.append(
        Paragraph(
            "Smart Shop AI Report",
            style['Title']
        )
    )

    story.append(
        Spacer(1, 20)
    )

    story.append(
        Paragraph(
            f"Generated at: {datetime.now()}",
            style['Normal']
        )
    )

    story.append(
        Paragraph(
            f"Total Users: {total_users}",
            style['Normal']
        )
    )

    story.append(
        Paragraph(
            f"Total Products: {total_products}",
            style['Normal']
        )
    )

    story.append(
        Paragraph(
            f"Total Orders: {total_orders}",
            style['Normal']
        )
    )

    story.append(
        Paragraph(
            f"Total Sales: ${total_sales}",
            style['Normal']
        )
    )

    if most_viewed:
        story.append(
            Paragraph(
                f"Most Viewed Product: {most_viewed['product__name']}",
                style['Normal']
            )
        )

    if best_selling:
        story.append(
            Paragraph(
                f"Best Selling Product: {best_selling['product__name']}",
                style['Normal']
            )
        )

    doc.build(story)

    pdf = buffer.getvalue()

    buffer.close()

    response = HttpResponse(
        content_type='application/pdf'
    )

    response[
        'Content-Disposition'
    ] = (
        'attachment; '
        'filename="report.pdf"'
    )

    response.write(pdf)

    return response