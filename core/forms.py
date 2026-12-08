from datetime import date
from decimal import Decimal
from django import forms


class OrderCreateForm(forms.Form):
    customer = forms.CharField(
        min_length=2,
        max_length=50,
        label="Customer Name",
        widget=forms.TextInput(attrs={"placeholder": "e.g. Vikram"}),
    )
    total = forms.IntegerField(
        min_value=100,
        max_value=1000000,
        label="Order Amount (INR)",
        widget=forms.NumberInput(attrs={"placeholder": "e.g. 6500"}),
    )
    notes = forms.CharField(
        required=False,
        max_length=120,
        label="Delivery Notes (Optional)",
    )


class InvoiceCreateForm(forms.Form):
    # 1. CharField with custom error_messages & clean_invoice_no()
    invoice_no = forms.CharField(
        max_length=15,
        label="Invoice Code",
        help_text="Format: INV- followed by digits (e.g. INV-905)",
        error_messages={
            "required": "Invoice code is mandatory for billing.",
            "max_length": "Invoice code cannot exceed 15 characters.",
        },
        widget=forms.TextInput(attrs={"placeholder": "INV-905"}),
    )

    # 2. EmailField with custom domain validation in clean_client_email()
    client_email = forms.EmailField(
        label="Corporate Client Email",
        help_text="Free public email domains (gmail.com, yahoo.com) are blocked.",
        widget=forms.EmailInput(attrs={"placeholder": "billing@company.com"}),
    )

    # 3. DecimalField for exact currency math
    amount = forms.DecimalField(
        min_value=Decimal("500.00"),
        max_digits=10,
        decimal_places=2,
        label="Gross Amount (INR)",
        widget=forms.NumberInput(attrs={"step": "0.01", "placeholder": "5000.00"}),
    )

    # 4. DecimalField with required=False & initial=0.00
    discount = forms.DecimalField(
        required=False,
        initial=Decimal("0.00"),
        min_value=Decimal("0.00"),
        max_digits=10,
        decimal_places=2,
        label="Discount Amount (INR)",
    )

    # 5. ChoiceField + URLField (Cross-validated in clean())
    payment_mode = forms.ChoiceField(
        choices=[("bank_transfer", "Bank Transfer"), ("online_gateway", "Online Gateway")],
        initial="bank_transfer",
        label="Payment Mode",
    )
    receipt_url = forms.URLField(
        required=False,
        label="Gateway Receipt URL",
        help_text="Required only when Payment Mode is Online Gateway.",
        widget=forms.URLInput(attrs={"placeholder": "https://pay.gateway.in/rcpt/123"}),
    )

    # 6. DateField with HTML5 date picker widget
    due_date = forms.DateField(
        initial=date.today,
        label="Due Date",
        widget=forms.DateInput(attrs={"type": "date"}),
    )

    # 7. BooleanField (Checkbox)
    paid = forms.BooleanField(
        required=False,
        initial=False,
        label="Mark as Immediately Settled",
    )

    # 8. Disabled read-only field (Server ignores any user tampering)
    tax_region = forms.CharField(
        initial="IN-GST-18%",
        disabled=True,
        required=False,
        label="Applied Tax Slab (Locked)",
    )

    # --- Single-Field Custom Validation 1 ---
    def clean_invoice_no(self):
        code = self.cleaned_data.get("invoice_no", "").strip().upper()
        if not code.startswith("INV-"):
            raise forms.ValidationError("Invoice code must start with 'INV-'.")
        suffix = code.replace("INV-", "", 1)
        if not suffix.isdigit():
            raise forms.ValidationError("Characters after 'INV-' must be numbers only (e.g. INV-905).")
        return code

    # --- Single-Field Custom Validation 2 ---
    def clean_client_email(self):
        email = self.cleaned_data.get("client_email", "").strip().lower()
        blocked_domains = ("gmail.com", "yahoo.com", "hotmail.com")
        domain = email.split("@")[-1]
        if domain in blocked_domains:
            raise forms.ValidationError(f"Personal domain '{domain}' is not allowed. Use a corporate email.")
        return email

    # --- Cross-Field Validation ---
    def clean(self):
        cleaned_data = super().clean()
        amount = cleaned_data.get("amount")
        discount = cleaned_data.get("discount") or Decimal("0.00")
        payment_mode = cleaned_data.get("payment_mode")
        receipt_url = cleaned_data.get("receipt_url")
        due_date = cleaned_data.get("due_date")

        # Rule 1: Discount cannot exceed 50% of gross amount
        if amount is not None and discount > (amount * Decimal("0.50")):
            self.add_error("discount", "Discount cannot exceed 50% of the gross invoice amount.")

        # Rule 2: Online Gateway requires a receipt URL
        if payment_mode == "online_gateway" and not receipt_url:
            self.add_error("receipt_url", "Gateway Receipt URL is mandatory for Online Gateway payments.")

        # Rule 3: Form-level non-field error (Past due date check)
        if due_date is not None and due_date < date.today():
            raise forms.ValidationError("Due date cannot be in the past. Select today or a future date.")

        return cleaned_data