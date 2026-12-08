from django.contrib import admin
from .models import Order

admin.site.site_header = "Operations Control Panel"
admin.site.site_title = "Ops Admin"
admin.site.index_title = "Order & Billing Management"


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("order_code", "customer_name", "amount", "status", "created_at")
    list_filter = ("status", "created_at")
    search_fields = ("order_code", "customer_name")
    list_editable = ("status",)
    ordering = ("-created_at",)
    readonly_fields = ("created_at",)

    actions = ["mark_as_delivered"]

    @admin.action(description="Mark selected orders as Delivered")
    def mark_as_delivered(self, request, queryset):
        updated = queryset.update(status="DELIVERED")
        self.message_user(request, f"{updated} orders marked as Delivered.")