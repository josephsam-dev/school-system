class SchoolMiddleware:

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):

        # ❌ Disable subdomain logic for now
        request.school = None

        response = self.get_response(request)
        return response