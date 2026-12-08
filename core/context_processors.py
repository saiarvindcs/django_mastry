def company_globals(request):
    return {
        "company_name": "Acme Logistics Pvt Ltd",
        "support_email": "ops@acmelogistics.in",
        "is_api_route": request.path.startswith("/api/"),
    }