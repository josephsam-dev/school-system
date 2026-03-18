from .models import School


class SchoolMiddleware:

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):

        host = request.get_host()
        parts = host.split(".")

        if len(parts) > 2:
            subdomain = parts[0]

            try:
                request.school = School.objects.get(slug=subdomain)
            except School.DoesNotExist:
                request.school = None
        else:
            request.school = None

        response = self.get_response(request)

        return response