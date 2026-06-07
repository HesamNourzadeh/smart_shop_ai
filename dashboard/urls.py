from django.urls import path

from .views import (
    dashboard_view,
    export_report_pdf
)

urlpatterns = [

    path(
        '',
        dashboard_view,
        name='dashboard'
    ),

    path(
        'report/',
        export_report_pdf,
        name='report_pdf'
    ),

]