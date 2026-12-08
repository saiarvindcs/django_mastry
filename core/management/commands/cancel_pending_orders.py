from django.core.management.base import BaseCommand, CommandError
from core.models import Order


class Command(BaseCommand):
    help = "Cancels PENDING orders above a specified amount threshold"

    def add_arguments(self, parser):
        parser.add_argument(
            "--min-amount",
            type=float,
            default=0.0,
            help="Only cancel pending orders with amount >= this value",
        )
        parser.add_argument(
            "--dry-run",
            action="store_true",
            help="Simulate the command without saving changes to DB",
        )

    def handle(self, *args, **options):
        min_amount = options["min_amount"]
        dry_run = options["dry_run"]

        if min_amount < 0:
            raise CommandError("Minimum amount cannot be negative.")

        queryset = Order.objects.filter(status="PENDING", amount__gte=min_amount)
        count = queryset.count()

        if count == 0:
            self.stdout.write(self.style.WARNING("No matching PENDING orders found."))
            return

        if dry_run:
            self.stdout.write(
                self.style.WARNING(f"[DRY RUN] {count} orders would be cancelled:")
            )
            for order in queryset:
                self.stdout.write(f" - {order.order_code} | {order.customer_name} | {order.amount}")
            return

        updated = queryset.update(status="CANCELLED")
        self.stdout.write(
            self.style.SUCCESS(f"Successfully cancelled {updated} PENDING orders.")
        )