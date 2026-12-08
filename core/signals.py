from django.db.models.signals import pre_save, post_save, post_delete
from django.dispatch import receiver
from .models import Order


@receiver(pre_save, sender=Order)
def normalize_order_code(sender, instance, **kwargs):
    # Database lo save avvakamunde order_code ni automatic ga UPPERCASE chesthundhi
    if instance.order_code:
        instance.order_code = instance.order_code.strip().upper()


@receiver(post_save, sender=Order)
def order_saved_handler(sender, instance, created, **kwargs):
    # `created` boolean chala important: True ante kotha record, False ante existing record edit
    if created:
        print(f"[SIGNAL - NEW ORDER] {instance.order_code} created for {instance.customer_name} (INR {instance.amount})")
    else:
        print(f"[SIGNAL - UPDATED] {instance.order_code} status is now {instance.status}")


@receiver(post_delete, sender=Order)
def order_deleted_handler(sender, instance, **kwargs):
    print(f"[SIGNAL - DELETED] {instance.order_code} was removed from DB")