from .models import School

class SchoolMiddleware:

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):

        school_id = request.session.get('school_id')

        print("MIDDLEWARE SCHOOL ID:", school_id)  # debug

        if school_id:
            try:
                request.school = School.objects.get(id=school_id)
                print("FOUND SCHOOL:", request.school)
            except School.DoesNotExist:
                request.school = None
                print("SCHOOL NOT FOUND")
        else:
            request.school = None
            print("NO SCHOOL IN SESSION")

        return self.get_response(request)