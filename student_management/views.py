
from urllib import request

from urllib import request

from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse
from django.db.models import Avg, Sum, F
from reportlab.pdfgen import canvas
import csv
import openpyxl
from django.contrib import messages
from django.utils import timezone
from .models import Subject, Class, Teacher, Student, Result

from .models import (
    Student,
    Class,
    Subject,
    Result,
    School,
    Attendance,
    Teacher
)

# 🎯 Default Subjects (Nigeria Standard)
DEFAULT_SUBJECTS = {


    "PRIMARY": [
        "English Language",
        "Mathematics",
        "Basic Science and Technology",
        "Civic Education",
        "Social Studies",
        "Cultural and Creative Arts",
        "Christian Religious Studies",
        "Islamic Religious Studies",
        "Physical and Health Education",
        "Computer Studies",
        "Agricultural Science",
        "Home Economics",
        "French Language",
        "Security Education"
    ],

    "JUNIOR": [
        "English Language",
        "Mathematics",
        "Basic Science",
        "Basic Technology",
        "Civic Education",
        "Social Studies",
        "Agricultural Science",
        "Computer Studies",
        "Business Studies",
        "Home Economics",
        "Cultural and Creative Arts",
        "Christian Religious Studies",
        "Islamic Religious Studies",
        "French Language",
        "Physical and Health Education"
    ],

    "SENIOR": [
        "English Language",
        "Mathematics",
        "Physics",
        "Chemistry",
        "Biology",
        "Further Mathematics",
        "Economics",
        "Government",
        "Geography",
        "Literature in English",
        "Commerce",
        "Accounting",
        "Agricultural Science",
        "Computer Science",
        "Civic Education"
    ]
}

def generate_default_subjects(school):
    from .models import Subject, Class

    classes = Class.objects.filter(school=school)

    for cls in classes:
        class_name = cls.name.lower()

        if "primary" in class_name:
            subjects = DEFAULT_SUBJECTS["PRIMARY"]
        elif "jss" in class_name or "junior" in class_name:
            subjects = DEFAULT_SUBJECTS["JUNIOR"]
        elif "ss" in class_name or "senior" in class_name:
            subjects = DEFAULT_SUBJECTS["SENIOR"]
        else:
            continue

        for subject_name in subjects:
            Subject.objects.get_or_create(
                school=school,
                name=subject_name,
                assigned_class=cls
            )
# ----------------------------
# Home Page (Frontend)
# ----------------------------
def home(request):
    teacher_email = request.session.get('teacher_email')

    # ✅ Always allow homepage access
    if request.GET.get('dashboard'):
        if teacher_email:
            try:
                teacher = Teacher.objects.get(email=teacher_email)

                if teacher.role == 'admin':
                    return redirect('admin_dashboard')
                else:
                    return redirect('teacher_dashboard')

            except Teacher.DoesNotExist:
                pass

    return render(request, "frontend/home.html")
# ----------------------------
# Attendance
# ----------------------------

from django.shortcuts import (
    render,
    redirect
)

from django.utils import timezone

from django.http import HttpResponse

from django.core.files.base import (
    ContentFile
)

from .models import (
    Teacher,
    Student,
    Attendance,
    TeacherAttendance
)

import base64


# ----------------------------
# STUDENT ATTENDANCE
# ----------------------------

def take_attendance(request):

    # 🔐 Session check
    teacher_id = request.session.get(
        "teacher_id"
    )

    if not teacher_id:

        return redirect(
            "teacher_login"
        )

    # 🔐 Get teacher
    try:

        teacher = Teacher.objects.get(
            id=teacher_id
        )

    except Teacher.DoesNotExist:

        return redirect(
            "teacher_login"
        )

    # ✅ Teacher class
    teacher_class = (
        teacher.class_assigned
    )

    if not teacher_class:

        return HttpResponse(
            "No class assigned to this teacher yet."
        )

    # ✅ Students
    students = Student.objects.filter(

        student_class=teacher_class,

        school=teacher.school

    )

    # ✅ Date
    today = timezone.now().date()

    # ✅ Attendance
    taken_attendance = Attendance.objects.filter(

        date=today,

        student__student_class=
        teacher_class

    )

    # ✅ Map
    attendance_map = {

        att.student_id: att.status

        for att in taken_attendance

    }

    # ✅ Build list
    students_with_status = []

    for student in students:

        students_with_status.append({

            "obj": student,

            "status":
            attendance_map.get(
                student.id
            )

        })

    # ✅ HANDLE POST
    if request.method == "POST":

        for student in students:

            status = request.POST.get(

                f"status_{student.id}",

                "Absent"

            )

            Attendance.objects.update_or_create(

                student=student,

                date=today,

                defaults={
                    "status": status
                }

            )

        return redirect(
            "take_attendance"
        )

    # ✅ FINAL RETURN
    return render(

        request,

        "student_management/attendance.html",

        {

            "students_with_status":
            students_with_status,

            "teacher_class":
            teacher_class

        }

    )


# ----------------------------
# TEACHER CLOCK IN
# ----------------------------

def teacher_clock_in(request):

    if request.method == "POST":

        teacher_id = request.session.get(
            "teacher_id"
        )

        if not teacher_id:

            return redirect(
                "teacher_login"
            )

        teacher = Teacher.objects.get(
            id=teacher_id
        )

        selfie = request.POST.get(
            "selfie"
        )

        image = None

        # ✅ Convert base64 image
        if selfie:

            format, imgstr = selfie.split(
                ";base64,"
            )

            ext = format.split("/")[-1]

            image = ContentFile(

                base64.b64decode(imgstr),

                name=
                f"teacher_{teacher.id}.{ext}"

            )

        # ✅ Save attendance
        TeacherAttendance.objects.create(

            teacher=teacher,

            school=teacher.school,

            selfie=image,

            clock_in=timezone.now(),

            status="Present"

        )

        return redirect(
            "teacher_dashboard"
        )

    return redirect(
        "teacher_dashboard"
    )
# ----------------------------
# Parent Result Checker
# ----------------------------
def check_result(request):

    school = None
    student = None
    results = []
    total = 0
    average = 0
    error = None

    if request.method == "POST":
        admission_number = request.POST.get("admission_number")
        dob = request.POST.get("date_of_birth")

        student = Student.objects.filter(
            admission_number=admission_number,
            date_of_birth=dob
        ).first()

        if student:
            school = student.school

            results = Result.objects.filter(student=student)

            total = sum(r.ca_score + r.exam_score for r in results)
            average = total / results.count() if results.count() > 0 else 0
        else:
            error = "Invalid details"

    # ✅ THIS MUST BE INSIDE FUNCTION
    return render(request, "student_management/check_result.html", {
        "school": school,
        "student": student,
        "results": results,
        "total": total,
        "average": average,
        "error": error
    })
# ----------------------------
# School Dashboard
def school_dashboard(request):

    school_id = request.session.get('school_id')

    if not school_id:
        return redirect('school_login')

    school = School.objects.get(id=school_id)

    # 🔥 AUTO GENERATE SUBJECTS
    classes = Class.objects.filter(school=school)

    for cls in classes:
        generate_subjects_for_class(cls)

    # ✅ COUNTS
    total_students = Student.objects.filter(school=school).count()
    total_classes = Class.objects.filter(school=school).count()
    total_subjects = Subject.objects.filter(school=school).count()
    total_results = Result.objects.filter(student__school=school).count()
    total_attendance = Attendance.objects.filter(student__school=school).count()
    total_teachers = Teacher.objects.filter(school=school).count()

    activities = [
        f"{total_students} students registered",
        f"{total_results} results uploaded",
        f"{total_attendance} attendance taken"
    ]

    context = {
        "school": school,
        "total_students": total_students,
        "total_classes": total_classes,
        "total_subjects": total_subjects,
        "total_results": total_results,
        "total_attendance": total_attendance,
        "total_teachers": total_teachers,
        "activities": activities,
    }

    return render(request, "student_management/dashboard.html", context)
# Download Result PDF
# ----------------------------
from reportlab.pdfgen import canvas
from django.http import HttpResponse
from django.shortcuts import get_object_or_404

def download_result_pdf(request, student_id):

    # FIND STUDENT USING ADMISSION NUMBER
    student = get_object_or_404(
        Student,
        admission_number=student_id
    )

    # GET RESULTS
    results = Result.objects.filter(student=student)

    # CREATE PDF RESPONSE
    response = HttpResponse(content_type='application/pdf')

    response['Content-Disposition'] = (
        f'attachment; filename="{student.name}_result.pdf"'
    )

    # CREATE CANVAS
    p = canvas.Canvas(response)

    # SCHOOL NAME
    p.setFont("Helvetica-Bold", 16)
    p.drawCentredString(300, 800, student.school.name)

    # REPORT TITLE
    p.setFont("Helvetica-Bold", 14)
    p.drawCentredString(300, 780, "STUDENT REPORT CARD")

    # STUDENT INFO
    p.setFont("Helvetica", 12)

    p.drawString(80, 740, f"Name: {student.name}")
    p.drawString(80, 720, f"Class: {student.student_class}")
    p.drawString(80, 700, f"Admission No: {student.admission_number}")

    # TABLE START POSITION
    y = 640

    # TABLE HEADER
    p.setFont("Helvetica-Bold", 12)

    p.drawString(80, y, "Subject")
    p.drawString(250, y, "CA")
    p.drawString(300, y, "Exam")
    p.drawString(360, y, "Total")
    p.drawString(430, y, "Grade")

    # LINE
    y -= 10
    p.line(70, y, 520, y)

    y -= 20

    total_score = 0

    # RESULTS LOOP
    for r in results:

        total = r.ca_score + r.exam_score
        grade = r.grade()

        p.setFont("Helvetica", 11)

        p.drawString(80, y, r.subject.name)
        p.drawString(250, y, str(r.ca_score))
        p.drawString(300, y, str(r.exam_score))
        p.drawString(360, y, str(total))
        p.drawString(430, y, grade)

        total_score += total

        y -= 20

    # AVERAGE
    average = (
        total_score / results.count()
        if results.count() > 0
        else 0
    )

    y -= 20

    p.setFont("Helvetica-Bold", 12)

    p.drawString(80, y, f"Total Score: {total_score}")

    y -= 20

    p.drawString(80, y, f"Average Score: {round(average, 2)}")

    # FINISH PDF
    p.showPage()
    p.save()

    return response
# =========================
# Upload Result
# =========================
def result_dashboard(request):

    # 🔐 PROTECTION
    if not request.school:
        return redirect('school_login')

    school = request.school

    students = Student.objects.filter(school=school)

    student_results = []

    for student in students:
        total = Result.objects.filter(
            student=student,
            school=school   # ✅ ensure same school
        ).aggregate(
            total_score=Sum(F('ca_score') + F('exam_score'))
        )['total_score'] or 0

        student_results.append({
            'student': student,
            'total_score': total
        })

   
    # 🔥 SORT (HIGHEST FIRST)
    student_results = sorted(
        student_results,
        key=lambda x: x['total_score'],
        reverse=True
    )

    # 🔥 POSITION (RANKING)
    position = 1
    for result in student_results:
        result['position'] = position
        position += 1

    return render(request, "student_management/dashboard.html", {
        "student_results": student_results
    })

# ----------------------------
# Student Result Sheet
# ----------------------------
from django.shortcuts import render, redirect, get_object_or_404

def student_result(request, student_id):

    # 🔐 PROTECTION
    if not request.school:
        return redirect('school_login')

    school = request.school

    # ✅ Get student using admission number
    student = get_object_or_404(
        Student,
        admission_number=student_id,
        school=school   # ✅ FIXED
    )

    # ✅ Get results
    results = Result.objects.filter(student=student)

    # ✅ Calculate total & average
    total_score = sum([r.total_score() for r in results])
    average_score = total_score / results.count() if results.count() > 0 else 0

    # ✅ Get comments safely
    first_result = results.first()
    teacher_comment = first_result.teacher_comment if first_result else ""
    principal_comment = first_result.principal_comment if first_result else ""

    # ✅ Render page
    return render(request, "student_management/student_result.html", {
        "student": student,
        "results": results,
        "total_score": total_score,
        "average_score": round(average_score, 2),
        "school": student.school,
        "class_name": student.student_class,
        "teacher_comment": teacher_comment,
        "principal_comment": principal_comment
    })
# # ----------------------------
# Teacher Login
# ----------------------------
def teacher_login(request):
    error = None

    if request.method == "POST":
        email = request.POST.get("email").strip().lower()
        password = request.POST.get("password").strip()

        try:
            teacher = Teacher.objects.get(email__iexact=email)

            # 🔐 Check password
            if teacher.password != password:
                error = "Invalid password"

            # 🏫 Check school approval
            elif teacher.school.status != "approved":
                error = "Your school is awaiting admin approval."

            else:
                # ✅ SAVE SESSION
                request.session["teacher_id"] = teacher.id

                return redirect('teacher_dashboard')

        except Teacher.DoesNotExist:
            error = "Teacher not found"

    return render(request, "student_management/teacher_login.html", {
        "error": error
    })
# ==========================
# 👨‍🏫 TEACHER DASHBOARD
# ==========================
from django.shortcuts import render, redirect
from django.db.models import Avg, Sum, F
from .models import Teacher, Student, Subject, Result


from django.shortcuts import render, redirect
from django.utils import timezone
from django.db.models import F, Avg, Sum

from .models import (
    Teacher,
    Student,
    Subject,
    Result,
    TeacherAttendance
)


def teacher_dashboard(request):

    teacher_id = request.session.get("teacher_id")

    if not teacher_id:
        return redirect("teacher_login")

    try:
        teacher = Teacher.objects.get(id=teacher_id)

        print("LOGGED IN TEACHER:", teacher.name)
        print("ASSIGNED CLASS:", teacher.class_assigned)

    except Teacher.DoesNotExist:
        return redirect("teacher_login")

    # ✅ SCHOOL + CLASS
    school = teacher.school
    teacher_class = teacher.class_assigned

    # ✅ ATTENDANCE CHECK
    today = timezone.now().date()

    attendance_done = TeacherAttendance.objects.filter(
        teacher=teacher,
        date=today
    ).exists()

    # ❌ NO CLASS ASSIGNED
    if not teacher_class:

        return render(
            request,
            "student_management/teacher_dashboard.html",
            {
                "teacher": teacher,
                "student_count": 0,
                "subject_count": 0,
                "class_count": 0,
                "message": "No class assigned yet",
                "attendance_done": attendance_done,
            }
        )

    # ✅ STUDENTS
    students = Student.objects.filter(
        student_class=teacher_class,
        school=school
    )

    student_count = students.count()

    # ✅ SUBJECT COUNT
    subject_count = Subject.objects.filter(
        assigned_class=teacher_class,
        school=school
    ).count()

    # ✅ RESULTS
    results = Result.objects.filter(
        student__student_class=teacher_class,
        school=school
    )

    results_with_total = results.annotate(
        total=F("ca_score") + F("exam_score")
    )

    # ✅ PASS RATE
    total_results = results_with_total.count()

    passed_results = results_with_total.filter(
        total__gte=40
    ).count()

    pass_rate = 0

    if total_results > 0:
        pass_rate = (
            passed_results / total_results
        ) * 100

    # ✅ AVERAGE SCORE
    avg_data = results_with_total.aggregate(
        avg=Avg("total")
    )

    average_score = avg_data["avg"] or 0

    # ✅ TOP STUDENT
    top_student = results_with_total.values(
        "student__name"
    ).annotate(
        total_score=Sum("total")
    ).order_by(
        "-total_score"
    ).first()

    # ✅ FINAL RENDER
    return render(
        request,
        "student_management/teacher_dashboard.html",
        {
            "teacher": teacher,
            "students": students,
            "student_count": student_count,
            "subject_count": subject_count,
            "class_count": 1,
            "teacher_class": teacher_class,
            "pass_rate": pass_rate,
            "average_score": average_score,
            "top_student": top_student,

            # ✅ IMPORTANT
            "attendance_done": attendance_done,
        }
    )
# ----------------------------
# Add Comment
# ----------------------------
def add_comment(request, student_id):

    teacher_id = request.session.get("teacher_id")

    if not teacher_id:
        return redirect("teacher_login")

    teacher = Teacher.objects.get(id=teacher_id)

    # 🔐 SECURE STUDENT ACCESS (FIXED)
    try:
        student = Student.objects.get(
            id=student_id,
            school=teacher.school
        )
    except Student.DoesNotExist:
        return HttpResponse("Unauthorized", status=403)

    results = Result.objects.filter(student=student)

    if request.method == "POST":

        teacher_comment = request.POST.get("teacher_comment")
        principal_comment = request.POST.get("principal_comment")

        results.update(
            teacher_comment=teacher_comment,
            principal_comment=principal_comment
        )

        return redirect(f"/student-result/{student.id}/")

    return render(request, "student_management/add_comment.html", {
        "student": student
    })
# =========================================
# 📥 STUDENT UPLOAD (BULK UPLOAD FEATURE)
# =========================================

def upload_students(request):

    # 🔐 ADMIN PROTECTION
    teacher_email = request.session.get('teacher_email')

    if not teacher_email:
        return redirect('teacher_login')

    teacher = Teacher.objects.get(email=teacher_email)

    if teacher.role != 'admin':
        return redirect('teacher_dashboard')

    school = teacher.school  # 🔥 IMPORTANT

    if request.method == 'POST':
        file = request.FILES.get('file')

        if not file:
            return render(request, 'student_management/upload_students.html', {
                'error': 'No file uploaded'
            })

        try:
            decoded_file = file.read().decode('utf-8').splitlines()
            reader = csv.DictReader(decoded_file)

            for row in reader:

                # 🔐 CHECK duplicate per school
                if not Student.objects.filter(
                    admission_number=row['admission_number'],
                    school=school
                ).exists():

                    Student.objects.create(
    school=school,   # 🔥 ADD THIS LINE
    name=name,
    admission_number=admission_number,
    student_class=student_class,
    date_of_birth=dob
)

            return redirect('admin_dashboard')

        except Exception as e:
            return render(request, 'student_management/upload_students.html', {
                'error': f'Error: {str(e)}'
            })

    return render(request, 'student_management/upload_students.html')

# =========================================
# 👑 ADMIN DASHBOARD
# =========================================
def admin_dashboard(request):

    teacher_email = request.session.get('teacher_email')

    if not teacher_email:
        return redirect('teacher_login')

    teacher = Teacher.objects.get(email=teacher_email)

    # 🔐 ONLY ADMIN
    if teacher.role != 'admin':
        return redirect('teacher_dashboard')

    school = teacher.school  # ✅ keep only one

    # ✅ LOAD ONLY ONCE (INSIDE FUNCTION)
    if not Subject.objects.filter(school=school).exists():
        generate_default_subjects(school)

    # ✅ LOCKED TO SCHOOL
    students = Student.objects.filter(school=school)
    teachers = Teacher.objects.filter(school=school)
    classes = Class.objects.filter(school=school)
    subjects = Subject.objects.filter(school=school)
    results = Result.objects.filter(school=school)
    attendance = Attendance.objects.filter(school=school)

    from django.utils import timezone

    attendance_today = Attendance.objects.filter(
        student__school=school,
        date=timezone.now().date()
    )

    context = {
        "school": school,
        "total_students": students.count(),
        "total_teachers": teachers.count(),
        "total_classes": classes.count(),
        "total_subjects": subjects.count(),
        "total_results": results.count(),
        "total_attendance": attendance.count(),
        "attendance_today": attendance_today.count()
    }

    return render(request, "student_management/admin_dashboard.html", context)
# =========================================
# ➕ ADMIN ADD STUDENT
# =========================================
# ==========================
# 🎓 ADD STUDENT (ADMIN TEACHER)
# ==========================
from django.contrib import messages

def add_student(request):

    # 🔐 Check login
    teacher_id = request.session.get('teacher_id')

    if not teacher_id:
        return redirect('teacher_login')

    teacher = Teacher.objects.get(id=teacher_id)

    # 🔐 Only admin allowed
    if teacher.role != 'admin':
        return redirect('teacher_dashboard')

    school = teacher.school

    # 🔐 Only this school classes
    classes = Class.objects.all()

    if request.method == "POST":
        name = request.POST.get('name')
        student_class_id = request.POST.get('student_class')  # ✅ FIXED
        dob = request.POST.get('dob')

        # 🔒 Check duplicate
        if Student.objects.filter(
            school=school
        ).exists():

            messages.error(request, "Student with this admission number already exists")
            return redirect('add_student')

        try:
            # 🔐 Validate class
            student_class = Class.objects.get(id=student_class_id)

            Student.objects.create(
                school=school,
                name=name,
                admission_number=admission_number,
                student_class=student_class,
                date_of_birth=dob
            )

            messages.success(request, "Student added successfully!")

            return redirect('add_student')

        except Class.DoesNotExist:
            messages.error(request, "Invalid class selected")
            return redirect('add_student')

    return render(request, "student_management/add_student.html", {
    "classes": classes,
    "prefix": prefix
})
# =========================================
# ➕ ADMIN ADD TEACHER
# =========================================
from django.shortcuts import render, redirect
from django.contrib import messages
from .models import Teacher, Subject, Class


from django.shortcuts import render, redirect
from django.contrib import messages
from .models import Teacher, Subject, Class



# ----------------------------
# Teacher Results (View All Results for Assigned Class)
# ----------------------------
def teacher_results(request):

    # 🔐 Check if teacher is logged in
    teacher_id = request.session.get("teacher_id")

    if not teacher_id:
        return redirect("teacher_login")

    # 👨‍🏫 Get logged-in teacher
    teacher = Teacher.objects.get(id=teacher_id)

    # ✅ NEW SYSTEM (FIX)
    teacher_class = teacher.class_assigned

    # ⚠️ If no class assigned
    if not teacher_class:
        return render(request, "student_management/teacher_results.html", {
            "results": [],
            "error": "No class assigned to this teacher"
        })

    # 📊 Fetch results for ONLY teacher's class
    results = Result.objects.filter(
        student__student_class=teacher_class
    ).select_related("student", "subject")

    # 📤 Send results to template
    return render(request, "student_management/teacher_results.html", {
        "results": results
    })
# # ----------------------------
# ✏️ Edit Result
# ----------------------------
def edit_result(request, id):

    teacher_id = request.session.get("teacher_id")

    if not teacher_id:
        return redirect("teacher_login")

    try:
        teacher = Teacher.objects.get(id=teacher_id)
    except Teacher.DoesNotExist:
        return redirect("teacher_login")

    # 🔐 Secure result fetch
    try:
        result = Result.objects.get(
            id=id,
            student__student_class=teacher.assigned_class,
            student__school=teacher.school
        )
    except Result.DoesNotExist:
        return HttpResponse("Unauthorized", status=403)

    if request.method == "POST":
        result.ca_score = request.POST.get("ca_score")
        result.exam_score = request.POST.get("exam_score")
        result.term = request.POST.get("term")
        result.session = request.POST.get("session")
        result.save()

        return redirect("/teacher-results/")

    return render(request, "student_management/edit_result.html", {
        "result": result
    })




# ----------------------------
# 📅 Attendance History
# ----------------------------
def attendance_history(request):

    teacher_id = request.session.get("teacher_id")

    if not teacher_id:
        return redirect("teacher_login")

    teacher = Teacher.objects.get(id=teacher_id)

    selected_class = request.GET.get("class")
    selected_date = request.GET.get("date")

    attendance = Attendance.objects.filter(
        student__student_class=teacher.assigned_class,
        student__school=teacher.school
    )

    if selected_class:
        attendance = attendance.filter(student__student_class_id=selected_class)

    if selected_date:
        attendance = attendance.filter(date=selected_date)

    classes = Class.objects.filter(
    
).count()
    return render(request, "teacher/attendance_history.html", {
        "attendance": attendance,
        "classes": classes
    })


def admin_students(request):

    school_id = request.session.get('school_id')

    if not school_id:
        return redirect('school_login')

    students = Student.objects.filter(school_id=school_id)

    return render(request, "student_management/admin_students.html", {
        "students": students
    })

# ----------------------------
# ✏️ Edit Student
# ----------------------------
def edit_student(request, id):

    teacher_email = request.session.get('teacher_email')

    if not teacher_email:
        return redirect('teacher_login')

    teacher = Teacher.objects.get(email=teacher_email)

    if teacher.role != 'admin':
        return redirect('teacher_dashboard')

    # 🔐 Secure student
    try:
        student = Student.objects.get(id=id, school=teacher.school)
    except Student.DoesNotExist:
        return HttpResponse("Unauthorized", status=403)

    classes = Class.objects.filter(school=teacher.school)

    if request.method == "POST":
        student.name = request.POST.get('name')

        class_id = request.POST.get('class')
        student.student_class = Class.objects.get(
            id=class_id,
            school=teacher.school
        )

        student.date_of_birth = request.POST.get('dob')
        student.save()

        return redirect('admin_students')

    return render(request, "student_management/edit_student.html", {
        "student": student,
        "classes": classes
    })
def delete_student(request, id):

    teacher_email = request.session.get('teacher_email')

    if not teacher_email:
        return redirect('teacher_login')

    teacher = Teacher.objects.get(email=teacher_email)

    if teacher.role != 'admin':
        return redirect('teacher_dashboard')

    student = Student.objects.get(id=id)
    student.delete()

    return redirect('admin_students')


# ----------------------------
# 🏫 Register School
# ----------------------------
def register_school(request):

    error = None

    if request.method == "POST":
        name = request.POST.get("name")
        email = request.POST.get("email")
        password = request.POST.get("password")

        # 🔒 CHECK DUPLICATE EMAIL
        if School.objects.filter(email=email).exists():
            error = "A school with this email already exists!"
        else:
            School.objects.create(
                name=name,
                email=email,
                password=password
            )

            return render(request, "student_management/success.html")

    return render(request, "student_management/register_school.html", {
        "error": error
    })
# ----------------------------
# 🔐 School Login
# ----------------------------
from django.contrib.auth.hashers import check_password
from django.shortcuts import render, redirect
from .models import School

def school_login(request):
    error = None

    if request.method == "POST":
        email = request.POST.get("email")
        password = request.POST.get("password")

        try:
            school = School.objects.get(email=email)

            # 🔐 Check password first
            if not check_password(password, school.password):
                error = "Invalid password"

            # 🔐 Allow ONLY approved schools
            elif school.status != "approved":
                error = "Your school is awaiting approval"

            # ✅ Login success
            else:
                request.session['school_id'] = school.id
                return redirect('school_dashboard')

        except School.DoesNotExist:
            error = "School not found"

    return render(request, "school/login.html", {"error": error})
# ----------------------------
# Teacher Logout
# ----------------------------
def teacher_logout(request):
    request.session.pop("teacher_id", None)
    request.session.pop("teacher_email", None)
    return redirect("teacher_login")


# ----------------------------
# Teacher Students
# ----------------------------
def teacher_students(request):

    teacher_id = request.session.get("teacher_id")

    if not teacher_id:
        return redirect("teacher_login")

    teacher = Teacher.objects.get(id=teacher_id)

    # 🔐 ONLY teacher's class + school
    students = Student.objects.filter(
        student_class=teacher.assigned_class,
        school=teacher.school
    )

    return render(request, "student_management/teacher_students.html", {
        "students": students,
        "teacher": teacher
    })

from django.shortcuts import get_object_or_404

def approve_school(request, school_id):
    school = get_object_or_404(School, id=school_id)

    school.status = "approved"
    school.save()

    return redirect('approve_schools')



def assign_class(request):

    # 🔐 PROTECTION
    if not request.school:
        return redirect('school_login')

    school = request.school

    teachers = Teacher.objects.filter(school=school)
    classes = Class.objects.filter(school=school)

    if request.method == "POST":
        teacher_id = request.POST.get("teacher")
        class_id = request.POST.get("class")

        teacher = Teacher.objects.get(
            id=teacher_id,
            school=school   # 🔐 secure
        )

        class_obj = Class.objects.get(
            id=class_id,
            school=school   # 🔐 secure
        )

        # ✅ assign
        class_obj.teacher = teacher
        class_obj.save()

        return redirect("assign_class")

    return render(request, "student_management/assign_class.html", {
        "teachers": teachers,
        "classes": classes
    })
# =========================================
# 🔐 SCHOOL LOGOUT
# =========================================
from django.shortcuts import render, redirect
from django.contrib import messages
from .models import School, Teacher


# ==========================
# 🔐 SCHOOL LOGOUT
# ==========================
def school_logout(request):
    request.session.flush()
    return redirect('school_login')


# ==========================
# ➕ ADD TEACHER (SCHOOL)
# ==========================

# ==========================
# 🏫 ASSIGN CLASS TO TEACHER
# ==========================
from django.contrib import messages
def assign_class(request):

    # 🔐 PROTECTION
    if not request.school:
        return redirect('school_login')

    school = request.school

    # ✅ Only this school's data
    teachers = Teacher.objects.filter(school=school)
    classes = Class.objects.filter(school=school)

    if request.method == "POST":
        teacher_id = request.POST.get("teacher")
        class_id = request.POST.get("class")

        # 🔐 Secure queries
        teacher = Teacher.objects.get(id=teacher_id, school=school)
        class_obj = Class.objects.get(id=class_id, school=school)

        # 🔥 Assign class
        class_obj.teacher = teacher
        class_obj.save()

        messages.success(request, "Class assigned successfully")
        return redirect("assign_class")

    return render(request, "student_management/assign_class.html", {
        "teachers": teachers,
        "classes": classes
    })

# ==========================
# 🎓 ADD STUDENT (SCHOOL)
# ==========================
from django.shortcuts import render, redirect
from django.contrib import messages
from datetime import datetime
from .models import School, Student, Class


def add_student(request):

    if not request.school:
        return redirect('school_login')

    school = request.school
    prefix = school.name[:3].upper()
    classes = Class.objects.filter(school=school)

    if request.method == "POST":
        name = request.POST.get('name')
        student_class_id = request.POST.get('student_class')
        dob = request.POST.get('dob')

        # 🔢 Generate admission number
        last_student = Student.objects.filter(school=school).order_by('-id').first()

        if last_student:
            last_number = int(last_student.admission_number[-3:])
            new_number = last_number + 1
        else:
            new_number = 1

        admission_number = f"{prefix}{new_number:03d}"

        try:
            student_class = Class.objects.get(id=student_class_id, school=school)

            Student.objects.create(
                school=school,
                name=name,
                admission_number=admission_number,
                student_class=student_class,
                date_of_birth=dob
            )

            messages.success(request, "Student added successfully!")
            return redirect('add_student')

        except Class.DoesNotExist:
            messages.error(request, "Invalid class selected")
            return redirect('add_student')

    return render(request, "student_management/add_student.html", {
        "classes": classes,
        "prefix": prefix
    })
from django.contrib.auth.hashers import make_password
from django.shortcuts import render, redirect
from .models import School

def school_register(request):
    if request.method == "POST":
        name = request.POST['name']
        email = request.POST['email']
        phone = request.POST['phone']
        password = request.POST['password']

        # ❌ DO NOT HASH HERE
        School.objects.create(
            name=name,
            email=email,
            phone=phone,
            password=password   # ✅ plain password
        )

        return redirect('school_register')

    return render(request, 'student_management/register_school.html')



from django.shortcuts import render, get_object_or_404
from .models import Student, Result

def student_result(request, student_id):
    student = get_object_or_404(
    Student,
    admission_number=student_id
)

    results = Result.objects.filter(student=student)

    total_score = sum(r.total_score() for r in results)
    subject_count = results.count()
    average = total_score / subject_count if subject_count > 0 else 0

    context = {
        'student': student,
        'results': results,
        'total_score': total_score,
        'average': average
    }

    return render(request, 'student_management/student_result.html', context)

from django.shortcuts import render, redirect
from django.http import HttpResponse
from .models import Teacher, Student, Subject, Result


def upload_result(request):

    # 🔐 Check login
    teacher_id = request.session.get("teacher_id")
    if not teacher_id:
        return redirect("teacher_login")

    try:
        teacher = Teacher.objects.get(id=teacher_id)
    except Teacher.DoesNotExist:
        return redirect("teacher_login")

    teacher_class = teacher.class_assigned

    if not teacher_class:
        return HttpResponse("No class assigned to this teacher yet.")

    # ✅ Get students
    students = Student.objects.filter(
        student_class=teacher_class,
        school=teacher.school
    )

    # 🔥 Get selected student
    student_id = request.POST.get("student") or request.GET.get("student")

    # 🔥 Auto select first student (SAFE)
    if not student_id and students.exists():
        student_id = str(students.first().id)

    # 🔥 SUBJECT LOGIC (SAFE + FIXED)
    subjects = Subject.objects.none()

    if student_id:
        try:
            selected_student = Student.objects.get(
                id=student_id,
                school=teacher.school
            )

            class_name = teacher_class.name.upper()

            # ✅ SSS → department ONLY
            if class_name.startswith("SS"):

                # ⚠️ If no department, show nothing (avoid wrong subjects)
                if selected_student.department:
                    subjects = Subject.objects.filter(
                        school=teacher.school,
                        department=selected_student.department
                    ).order_by("name").distinct()
                else:
                    subjects = Subject.objects.none()

            # ✅ Primary + JSS → class ONLY
            else:
                subjects = Subject.objects.filter(
                    school=teacher.school,
                    assigned_class=teacher_class
                ).order_by("name").distinct()

        except Student.DoesNotExist:
            subjects = Subject.objects.none()

    error = None
    success = None

    # 🔥 HANDLE POST
    if request.method == "POST":

        subject_id = request.POST.get("subject")
        ca_score = request.POST.get("ca_score")
        exam_score = request.POST.get("exam_score")
        term = request.POST.get("term")
        session = request.POST.get("session")

        # ✅ Validation
        if not all([student_id, subject_id, ca_score, exam_score, term, session]):
            error = "All fields are required!"

        else:
            try:
                ca_score = int(ca_score)
                exam_score = int(exam_score)

                if ca_score > 40 or exam_score > 60:
                    error = "CA must be ≤ 40 and Exam ≤ 60"

                else:
                    student = Student.objects.get(
                        id=student_id,
                        school=teacher.school
                    )

                    subject = Subject.objects.get(
                        id=subject_id,
                        school=teacher.school
                    )

                    Result.objects.update_or_create(
                        student=student,
                        subject=subject,
                        term=term,
                        session=session,
                        defaults={
                            "school": teacher.school,
                            "ca_score": ca_score,
                            "exam_score": exam_score,
                        }
                    )

                    success = "Result saved successfully!"

            except ValueError:
                error = "Scores must be numbers!"
            except Student.DoesNotExist:
                error = "Invalid student"
            except Subject.DoesNotExist:
                error = "Invalid subject"

    # ✅ FINAL RETURN
    return render(request, "student_management/upload_result.html", {
        "students": students,
        "subjects": subjects,
        "selected_student": str(student_id) if student_id else "",
        "error": error,
        "success": success
    })
def add_class(request):
    if not request.school:
        return redirect('school_login')

    school = request.school

    # Get all teachers in this school
    teachers = Teacher.objects.filter(school=school)

    if request.method == "POST":
        name = request.POST.get('name')
        teacher_id = request.POST.get('teacher')

        teacher = None
        if teacher_id:
            teacher = Teacher.objects.get(id=teacher_id, school=school)

        # Create class with teacher
        Class.objects.create(
            name=name,
            school=school,
            teacher=teacher
        )

        return redirect('view_classes')

    return render(request, "student_management/add_class.html", {
        "teachers": teachers
    })


def view_classes(request):
    if not request.school:
        return redirect('school_login')

    school = request.school

    classes = Class.objects.filter(school=school)
    teachers = Teacher.objects.filter(school=school)

    return render(request, "student_management/classes.html", {
    "classes": classes,
    "teachers": teachers
})
from django.shortcuts import redirect

def assign_teacher(request):
    if not request.school:
        return redirect('school_login')

    school = request.school

    if request.method == "POST":
        class_id = request.POST.get('class_id')
        teacher_id = request.POST.get('teacher_id')  # ✅ FIXED NAME

        try:
            class_obj = Class.objects.get(id=class_id, school=school)
            teacher = Teacher.objects.get(id=teacher_id, school=school)

            class_obj.teacher = teacher
            class_obj.save()

        except Exception as e:
            print("ERROR:", e)  # 👈 helps debugging

    return redirect('view_classes')  # ✅ ALWAYS RETURN

from django.contrib.auth.hashers import make_password

def edit_teacher(request, teacher_id):
    if not request.school:
        return redirect('school_login')

    school = request.school
    print("REQUEST SCHOOL:", request.school)
    print("REQUEST SCHOOL ID:", request.school.id)
    print("TEACHERS:", Teacher.objects.values('id', 'school_id'))
    teacher = get_object_or_404(Teacher, id=teacher_id, school_id=school.id)

    if request.method == "POST":
        teacher.name = request.POST.get('name')
        teacher.email = request.POST.get('email')

        password = request.POST.get('password')
        if password:
            teacher.password = make_password(password)

        teacher.save()
        return redirect('view_teachers')

    return render(request, "student_management/edit_teacher.html", {
        "teacher": teacher
    })

from django.views.decorators.http import require_POST

@require_POST
def delete_teacher(request, teacher_id):
    if not request.school:
        return redirect('school_login')

    school = request.school
    teacher = get_object_or_404(Teacher, id=teacher_id, school=school)

    teacher.delete()
    return redirect('view_teachers')

def view_teachers(request):
    if not request.school:
        return redirect('school_login')

    school = request.school
    teachers = Teacher.objects.all()   # or filter()

    print("TEACHERS:", teachers)   # 👈 PUT IT HERE

    return render(request, "student_management/teachers.html", {
        "teachers": teachers
        
    })


def class_students(request, class_id):
    if not request.school:
        return redirect('school_login')

    school = request.school

    selected_class = get_object_or_404(
        Class,
        id=class_id,
        school=school
    )

    students = Student.objects.filter(
        student_class=selected_class
    )

    return render(request, "student_management/class_students.html", {
        "class": selected_class,
        "students": students
    })


def add_subject(request):
    school = School.objects.first()

    if request.method == "POST":
        print(request.POST)

        subject_name = request.POST.get("subject_name")
        custom_subject = request.POST.get("custom_subject")
        level = request.POST.get("level")
        department = request.POST.get("department")

        final_subject = custom_subject if custom_subject else subject_name

        # 🔥 ONLY SENIOR ALLOWED
        if level == "SENIOR" and final_subject:

            # 🔥 English & Maths always GENERAL
            if final_subject in ["English", "Mathematics"]:
                department = "GENERAL"

            classes = Class.objects.filter(school=school)

            for cls in classes:
                name = cls.name.lower()

                # 🔥 Add to SS1, SS2, SS3
                if name.startswith("ss"):

                    Subject.objects.get_or_create(
                        school=school,
                        name=final_subject,
                        assigned_class=cls,
                        defaults={
                            "department": department or "GENERAL"
                        }
                    )

            return render(request, "student_management/add_subject.html", {
                "success": f"{final_subject} added successfully!"
            })

        return render(request, "student_management/add_subject.html", {
            "error": "Only Senior Secondary subjects can be added here."
        })

    return render(request, "student_management/add_subject.html")

def load_default_subjects(request):
    if not request.school:
        return redirect("school_login")

    print("🚀 FUNCTION CALLED")

    school = request.school

    classes = Class.objects.filter(school=school).distinct()

    print("📚 CLASSES FOUND:", classes)

    PRIMARY = [
    "Mathematics",
    "English Studies",
    "Basic Science",
    "Social Studies",
    "Civic Education",
    "Computer Studies"
]
    JUNIOR = [
    "Mathematics",
    "English Studies",
    "Basic Science",
    "Basic Technology",
    "Civic Education",
    "Agricultural Science",
    "Computer Studies"
]
    SENIOR = [
    "Mathematics",
    "English Studies",
    "Physics",
    "Chemistry",
    "Biology",
    "Economics",
    "Government",
    "Computer Science"
]
    for cls in classes:
        print("👉 PROCESSING CLASS:", cls.name)

        if "Primary" in cls.name:
            subjects = PRIMARY
        elif "JSS" in cls.name:
            subjects = JUNIOR
        elif "SS" in cls.name:
            subjects = SENIOR
        else:
            subjects = PRIMARY

        for sub in subjects:
            print("   ➕ Adding subject:", sub)

            Subject.objects.get_or_create(
                name=sub,
                school=school,
                assigned_class=cls
            )

    return redirect("view_subjects")
from collections import defaultdict


from collections import defaultdict


from collections import defaultdict

def view_subjects(request):
    if not request.school:
        return redirect("school_login")

    school = request.school
    subjects = Subject.objects.filter(school=school)

    primary = defaultdict(list)
    jss = defaultdict(list)
    ss = defaultdict(list)

    for sub in subjects:
        class_name = sub.assigned_class.name

        if "primary" in class_name.lower():
            primary[sub.name].append(class_name)

        elif "jss" in class_name.lower():
            jss[sub.name].append(class_name)

        elif "ss" in class_name.lower():
            ss[sub.name].append(class_name)

    return render(request, "student_management/subjects.html", {
        "primary_subjects": dict(primary),
        "jss_subjects": dict(jss),
        "ss_subjects": dict(ss),
    })
def generate_subjects_for_class(cls):
    name = cls.name.lower()

    # PRIMARY
    if "primary" in name:
        subjects = [
            "Mathematics",
            "English Studies",
            "Basic Science",
            "Social Studies",
            "Civic Education",
            "Computer Studies"
        ]

    # JSS
    elif name.startswith("jss"):
        subjects = [
            "Mathematics",
            "English Studies",
            "Basic Science",
            "Basic Technology",
            "Civic Education",
            "Agricultural Science",
            "Computer Studies"
        ]

    # SS
    elif name.startswith("ss"):
        return

    else:
        return

    # ✅ SAVE SUBJECTS (FINAL FIX)
    for subject_name in subjects:
        Subject.objects.get_or_create(
            name=subject_name,
            assigned_class=cls,
            school=cls.school
        )

def edit_subject(request, subject_id):
    if not request.school:
        return redirect('school_login')

    subject = Subject.objects.get(id=subject_id, school=request.school)

    if request.method == 'POST':
        subject.name = request.POST.get('name')
        subject.level = request.POST.get('level')
        subject.save()

        return redirect('subjects')

    return render(request, 'edit_subject.html', {'subject': subject})



def delete_subject(request, subject_id):
    if not request.school:
        return redirect('school_login')

    subject = Subject.objects.get(id=subject_id, school=request.school)
    subject.delete()

    return redirect('subjects')



def add_teacher(request):

    if not request.school:
        return redirect('school_login')

    school = request.school

    if request.method == "POST":
        name = request.POST.get('name')
        email = request.POST.get('email')
        password = request.POST.get('password')
        class_id = request.POST.get('class_id')

        if not name or not email or not password or not class_id:
            messages.error(request, "All fields are required")
            return redirect('add_teacher')

        if Teacher.objects.filter(email=email, school=school).exists():
            messages.error(request, "Teacher already exists")
            return redirect('add_teacher')

        # ✅ VERY IMPORTANT — GET CLASS FIRST
        selected_class = Class.objects.get(id=class_id, school=school)

        teacher = Teacher.objects.create(
            school=school,
            name=name,
            email=email,
            password=password,
            class_assigned=selected_class
        )

        # ✅ AUTO SUBJECTS
        subjects = Subject.objects.filter(
            school=school,
            assigned_class=selected_class
        )

        teacher.subjects.set(subjects)

        messages.success(request, "Teacher added successfully!")
        return redirect('add_teacher')

    classes = Class.objects.filter(school=school)

    return render(request, 'student_management/add_teacher.html', {
        'classes': classes
    })
from django.http import JsonResponse
from django.db.models import Q
from .models import Subject, Student

def get_subjects(request):
    student_id = request.GET.get('student')

    try:
        student = get_object_or_404(Student, id=student_id)

        subjects = Subject.objects.filter(
            school=student.school,
            assigned_class=student.student_class
        )

        # 🔥 TEMP DEBUG: REMOVE FILTER FIRST
        data = list(subjects.values('id', 'name'))

        return JsonResponse(data, safe=False)

    except Exception as e:
        return JsonResponse({'error': str(e)}, safe=False)
    


def bulk_upload_results(request):

    if request.method == "POST" and request.FILES.get("excel_file"):

        excel_file = request.FILES["excel_file"]

        workbook = openpyxl.load_workbook(excel_file)
        sheet = workbook.active

        for row in sheet.iter_rows(min_row=2, values_only=True):

            student_id = row[0]
            subject_name = row[1]
            ca_score = row[2]
            exam_score = row[3]
            term = row[4]
            session = row[5]

            try:

                student = Student.objects.get(id=student_id)

                subject = Subject.objects.get(
                    name=subject_name
                )

                Result.objects.create(
                    school=student.school,
                    student=student,
                    subject=subject,
                    ca_score=ca_score,
                    exam_score=exam_score,
                    term=term,
                    session=session
                )

                print("RESULT SAVED")

            except Exception as e:

                print("UPLOAD ERROR:", e)

        messages.success(
            request,
            "Results uploaded successfully!"
        )

        return redirect("bulk_upload_results")

    return render(
        request,
        "student_management/bulk_upload.html"
    )
def bulk_upload_students(request):

    if request.method == "POST":

        excel_file = request.FILES.get("excel_file")

        workbook = openpyxl.load_workbook(excel_file)
        sheet = workbook.active

        school = School.objects.first()

        for row in sheet.iter_rows(min_row=2, values_only=True):

            name = row[0]
            class_name = row[1]
            gender = row[2]

            try:
                student_class = Class.objects.get(name=class_name)

                Student.objects.create(
                    school=school,
                    name=name,
                    student_class=student_class,
                    gender=gender
                )

            except:
                continue

        return HttpResponse("Students Uploaded Successfully")

    return render(request, "student_management/bulk_students.html")



def bulk_upload_results_excel(request):

    if request.method == "POST":

        excel_file = request.FILES.get("excel_file")

        workbook = openpyxl.load_workbook(excel_file)
        sheet = workbook.active

        for row in sheet.iter_rows(min_row=2, values_only=True):

            admission_no = str(row[0]).strip()
            subject_name = str(row[1]).strip()
            ca_score = row[2]
            exam_score = row[3]
            term = row[4]
            session = row[5]

            try:

                # FIND STUDENT
                student = Student.objects.get(
                    admission_number=admission_no
                )

                # FIND SUBJECT
                subject = Subject.objects.filter(
                    name__iexact=subject_name
                ).first()

                if student and subject:

                    print(student.name, subject.name)

                    # SAVE RESULT
                    Result.objects.create(
                        school=student.school,
                        student=student,
                        subject=subject,
                        ca_score=ca_score,
                        exam_score=exam_score,
                        term=term,
                        session=session
                    )

                    print("RESULT SAVED")

                else:

                    print("Subject not found:", subject_name)

            except Exception as e:

                print("UPLOAD ERROR:", e)

                continue

        return HttpResponse("Results Uploaded Successfully")

    return render(
        request,
        "student_management/bulk_results_excel.html"
    )


def teacher_upload_results(request):

    teacher_id = request.session.get('teacher_id')

    if not teacher_id:
        return redirect('teacher_login')

    teacher = Teacher.objects.get(id=teacher_id)

    students = Student.objects.filter(
        student_class=teacher.class_assigned
    )

    subjects = teacher.subjects.all()

    # SAVE RESULTS
    if request.method == "POST":

        for student in students:
            for subject in subjects:

                ca = request.POST.get(
                    f'ca_{student.id}_{subject.id}'
                )

                exam = request.POST.get(
                    f'exam_{student.id}_{subject.id}'
                )

                if ca and exam:

                    Result.objects.update_or_create(

                        student=student,
                        subject=subject,

                        defaults={
                            'ca_score': ca,
                            'exam_score': exam
                        }
                    )

        return redirect('teacher_upload_results')

    context = {
        'teacher': teacher,
        'students': students,
        'subjects': subjects
    }

    return render(
        request,
        'student_management/teacher_upload_results.html',
        context
    )

from django.shortcuts import redirect
from django.utils import timezone
from django.core.files.base import ContentFile
import base64


from django.core.files.base import ContentFile
from django.shortcuts import redirect
from django.contrib import messages
from django.utils import timezone
import base64

def teacher_clock_in(request):

    if request.method == "POST":

        teacher = Teacher.objects.get(
            id=request.session["teacher_id"]
        )

        # Check if already clocked in today
        today = timezone.now().date()

        already_done = TeacherAttendance.objects.filter(
            teacher=teacher,
            date=today
        ).exists()

        if already_done:
            messages.info(
                request,
                "You have already clocked in today."
            )
            return redirect("teacher_dashboard")

        selfie = request.POST.get("selfie")

        image = None

        # Process selfie only if a valid image exists
        if selfie and ";base64," in selfie:

            try:

                format, imgstr = selfie.split(
                    ";base64,"
                )

                ext = format.split("/")[-1]

                image = ContentFile(
                    base64.b64decode(imgstr),
                    name=f"teacher_{teacher.id}_{today}.{ext}"
                )

            except Exception as e:

                print("SELFIE ERROR:", e)

                messages.error(
                    request,
                    "Invalid selfie image."
                )

                return redirect(
                    "teacher_dashboard"
                )

        else:

            messages.error(
                request,
                "Please capture a selfie before clocking in."
            )

            return redirect(
                "teacher_dashboard"
            )

        TeacherAttendance.objects.create(

            teacher=teacher,

            school=teacher.school,

            clock_in=timezone.now(),

            selfie=image,

            status="Present"

        )

        messages.success(
            request,
            "Attendance recorded successfully."
        )

        return redirect(
            "teacher_dashboard"
        )

    return redirect(
        "teacher_dashboard"
    )


def teacher_attendance_records(request):

    records = TeacherAttendance.objects.all().order_by("-clock_in")

    return render(
        request,
        "student_management/teacher_attendance_records.html",
        {
            "records": records
        }
    )