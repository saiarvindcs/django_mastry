from django.shortcuts import render,redirect
import json
from http import HTTPStatus
# Create your views here.
from django.http import Http404, JsonResponse,HttpResponse
from django.urls import reverse,reverse_lazy
from django.views import View
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.views.generic import TemplateView,RedirectView
from .forms import OrderCreateForm,InvoiceCreateForm
PRODUCTS = {
    1: {"name": "Laptop", "price": 55000},
    2: {"name": "Keyboard", "price": 1500},
}


def product_detail(request, product_id):
    item = PRODUCTS.get(product_id)
    if not item:
        return JsonResponse({"error": "Product not found"}, status=404)
    return JsonResponse({"id": product_id, "name": item["name"], "price": item["price"]})


def category_items(request, category_name):
    return JsonResponse({"category": category_name, "status": "available"})


def archive_by_year(request, year):
    return JsonResponse({"archive_year": year})

def product_list(request):
    my_url=reverse("product-list")
    return JsonResponse({"generated_url":my_url})


#-------- FBV: Orders.... ----------
ORDERS_STORE = [
    {"order_id": "ORD-101", "customer": "Arjun", "total": 4500},
    {"order_id": "ORD-102", "customer": "Sneha", "total": 8200},
]

@csrf_exempt
def order_collection_fbv(request):
    if request.method == "GET":
        return JsonResponse({"count": len(ORDERS_STORE), "orders": ORDERS_STORE}, status=200)

    if request.method == "POST":
        body = json.loads(request.body or "{}")
        new_order = {
            "order_id": f"ORD-{100 + len(ORDERS_STORE) + 1}",
            "customer": body.get("customer", "Unknown"),
            "total": body.get("total", 0),
        }
        ORDERS_STORE.append(new_order)
        return JsonResponse({"created": new_order}, status=201)

    return JsonResponse({"error": "Method not allowed"}, status=405)


# --- New CBV: Invoices ---
INVOICES_STORE = [
    {"invoice_no": "INV-901", "amount": 4500, "paid": True},
    {"invoice_no": "INV-902", "amount": 8200, "paid": False},
]


class InvoiceCollectionCBV(View):
    http_method_names = ["get", "post"]

    def get(self, request):
        status_filter = request.GET.get("paid")
        if status_filter is not None:
            is_paid = status_filter.lower() == "true"
            filtered = [inv for inv in INVOICES_STORE if inv["paid"] == is_paid]
            return JsonResponse({"invoices": filtered}, status=200)
        return JsonResponse({"invoices": INVOICES_STORE}, status=200)

    def post(self, request):
        body = json.loads(request.body or "{}")
        new_invoice = {
            "invoice_no": f"INV-{900 + len(INVOICES_STORE) + 1}",
            "amount": body.get("amount", 0),
            "paid": bool(body.get("paid", False)),
        }
        INVOICES_STORE.append(new_invoice)
        return JsonResponse({"created": new_invoice}, status=201)


#-----------Generic Views -----------

# --- New Generic Views ---
class SystemStatusTemplateView(TemplateView):
    template_name = "core/system_status.html"
    extra_context = {"service_name": "Core API Gateway", "environment": "Development"}

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["total_products"] = len(ORDERS_STORE)
        return context


class LegacyProductsRedirectView(RedirectView):
    pattern_name = "product-list"
    permanent = False
    query_string = True


def inspect_request_view(request):
    details = {
        "method": request.method,
        "path": request.path,
        "full_url": request.build_absolute_uri(),
        "query_params": dict(request.GET),
        "client_ip": request.META.get("REMOTE_ADDR"),
        "user_agent": request.headers.get("User-Agent"),
    }
    return JsonResponse(details, status=200, json_dumps_params={"indent": 2})


def export_orders_csv_view(request):
    lines = ["order_id,customer,total"]
    for order in ORDERS_STORE:
        lines.append(f"{order['order_id']},{order['customer']},{order['total']}")

    csv_content = "\n".join(lines)
    response = HttpResponse(
        content=csv_content,
        content_type="text/csv",
        status=200,
        headers={"Content-Disposition": 'attachment; filename="orders_report.csv"'},
    )
    return response


def top_customers_list_view(request):
    customers = [order["customer"] for order in ORDERS_STORE]
    # List ni root JSON ga pampali ante safe=False mandatory
    return JsonResponse(customers, safe=False, status=200)

PAYMENTS = {
    10: {"status": "settled", "amount": 4500},
    11: {"status": "failed", "amount": 1200},
}


def checkout_redirect_view(request):
    # Query parameter base chesukoni conditional redirect cheyatam
    cart_empty = request.GET.get("empty", "false").lower() == "true"
    if cart_empty:
        return redirect("product-list")  # 302 redirect to /api/products/
    return redirect("order-list")  # 302 redirect to /api/orders/


def payment_status_view(request, payment_id):
    payment = PAYMENTS.get(payment_id)
    if not payment:
        # Standard Django exception: DEBUG=True lo yellow 404, DEBUG=False lo 404 page
        raise Http404(f"Payment ID {payment_id} does not exist")

    if payment["status"] == "failed":
        return JsonResponse(
            {"payment_id": payment_id, "error": "Transaction declined by bank"},
            status=HTTPStatus.PAYMENT_REQUIRED,  # 402 status code
        )

    return JsonResponse(
        {"payment_id": payment_id, "status": payment["status"], "amount": payment["amount"]},
        status=HTTPStatus.OK,  # 200 status code
    )


# --- New Views: Request Methods, Headers, Cookies ---
@csrf_exempt
@require_http_methods(["GET", "POST"])
def api_key_verify_view(request):
    # Case-insensitive header lookup
    api_key = request.headers.get("X-Api-Key")
    if api_key != "secret-key-2026":
        return JsonResponse({"error": "Invalid or missing X-Api-Key header"}, status=401)

    response = JsonResponse({"authenticated": True, "method_used": request.method}, status=200)
    # Custom response header attach cheyatam
    response["X-Auth-Verified"] = "true"
    return response


def user_cookie_preferences_view(request):
    action = request.GET.get("action")

    if action == "set":
        theme_val = request.GET.get("theme", "dark")
        response = JsonResponse({"message": f"Cookie set to {theme_val}"})
        response.set_cookie(
            key="ui_theme",
            value=theme_val,
            max_age=3600,
            httponly=True,
            samesite="Lax",
        )
        return response

    if action == "clear":
        response = JsonResponse({"message": "Cookie deleted"})
        response.delete_cookie("ui_theme")
        return response

    # Default: Browser pampina cookie ni read cheyatam
    current_theme = request.COOKIES.get("ui_theme", "not-set")
    return JsonResponse({"current_ui_theme": current_theme, "all_cookies": request.COOKIES})


# --- New Section 1C View: DTL Variables, Filters, Tags ---
def order_board_view(request):
    context = {
        "board_title": "daily order summary",
        "orders": ORDERS_STORE,
    }
    return render(request, "core/order_board.html", context)

def invoice_board_view(request):
    context = {"invoices": INVOICES_STORE}
    return render(request, "core/invoice_board.html", context)

def home_view(request):
    return render(request, "core/home.html")


def order_create_view(request):
    if request.method == "POST":
        form = OrderCreateForm(request.POST)
        if form.is_valid():
            # cleaned_data lo exact validated Python types (str, int) untayi
            new_order = {
                "order_id": f"ORD-{100 + len(ORDERS_STORE) + 1}",
                "customer": form.cleaned_data["customer"],
                "total": form.cleaned_data["total"],
            }
            ORDERS_STORE.append(new_order)
            # Post/Redirect/Get (PRG) pattern: Refresh chesthe duplicate submit avvakunda redirect chestham
            return redirect("order-board")
    else:
        form = OrderCreateForm()

    return render(request, "core/order_create.html", {"form": form})



def invoice_create_view(request):
    if request.method == "POST":
        form = InvoiceCreateForm(request.POST)
        if form.is_valid():
            net_amount = form.cleaned_data["amount"] - (form.cleaned_data["discount"] or 0)
            new_invoice = {
                "invoice_no": form.cleaned_data["invoice_no"],
                "amount": float(net_amount),
                "paid": form.cleaned_data["paid"],
            }
            INVOICES_STORE.append(new_invoice)
            return redirect("invoice-board")
    else:
        form = InvoiceCreateForm()

    return render(request, "core/invoice_create.html", {"form": form})


def csrf_lab_view(request):
    form_message = None
    if request.method == "POST":
        note = request.POST.get("note", "")
        form_message = f"Verified POST accepted by CsrfViewMiddleware: '{note}'"
    return render(request, "core/csrf_lab.html", {"form_message": form_message})


def csrf_ajax_endpoint(request):
    if request.method == "POST":
        data = json.loads(request.body or "{}")
        return JsonResponse({"status": "verified", "received": data}, status=200)
    return JsonResponse({"error": "POST only"}, status=405)


def cart_manager_view(request):
    # 1. Server-side session nundi existing cart teesukovatam
    cart = request.session.get("cart", [])

    action = request.GET.get("action")
    item = request.GET.get("item")

    if action == "add" and item:
        cart.append(item)
        request.session["cart"] = cart
        request.session.modified = True  # Nested list change ayyindani Django ki cheppatam
        return JsonResponse({"message": f"Added {item}", "cart": cart})

    if action == "clear":
        request.session.flush()  # Server session + browser sessionid rendu wipe avuthayi
        return JsonResponse({"message": "Cart and session cleared", "cart": []})

    return JsonResponse({
        "session_key": request.session.session_key,
        "cart_items": cart,
        "total_items": len(cart),
    })


def theme_cookie_view(request):
    selected_theme = request.GET.get("set_theme")

    if selected_theme:
        response = JsonResponse({"status": "saved", "theme": selected_theme})
        # httponly=True ante JavaScript document.cookie dwara hack cheyaledu
        response.set_cookie("site_theme", selected_theme, max_age=3600, httponly=True)
        return response

    current_theme = request.COOKIES.get("site_theme", "default-light")
    return JsonResponse({"active_theme": current_theme})