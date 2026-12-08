from django.urls import path, re_path
from django.views.generic import RedirectView
from . import views


urlpatterns = [
  path("products/<int:product_id>/",views.product_detail,name="product-detail"),
  path("category/<slug:category_name>/", views.category_items, name="category-items"),
    re_path(r"^archive/(?P<year>[0-9]{4})/$", views.archive_by_year, name="archive-year"),
    path("items/",views.product_list,name="product-list"),
    path("orders/", views.order_collection_fbv, name="order-list"),
    path("invoices/", views.InvoiceCollectionCBV.as_view(), name="invoice-list"),
    path("system-status/", views.SystemStatusTemplateView.as_view(), name="system-status"),
    path("legacy-products/", views.LegacyProductsRedirectView.as_view(), name="legacy-products"),
    # Inline shortcut: Separate class rayakunda direct urls.py lo ne RedirectView vadachu
    path("old-orders/", RedirectView.as_view(pattern_name="core:order-list", permanent=False), name="old-orders"),
    path("request-inspector/", views.inspect_request_view, name="request-inspector"),
    path("orders-export/", views.export_orders_csv_view, name="orders-export"),
    path("top-customers/", views.top_customers_list_view, name="top-customers"),
    path("checkout/", views.checkout_redirect_view, name="checkout"),
    path("payments/<int:payment_id>/", views.payment_status_view, name="payment-status"),
path("api-key-check/", views.api_key_verify_view, name="api-key-check"),
    path("preferences/", views.user_cookie_preferences_view, name="preferences"),
    path("order-board/", views.order_board_view, name="order-board"),
    path("invoice-board/", views.invoice_board_view, name="invoice-board"),
    path("order-create/", views.order_create_view, name="order-create"),
    path("invoice-create/", views.invoice_create_view, name="invoice-create"),
    path("csrf-lab/", views.csrf_lab_view, name="csrf-lab"),
    path("csrf-ajax/", views.csrf_ajax_endpoint, name="csrf-ajax-endpoint"),
]