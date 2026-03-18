from django.shortcuts import render, redirect
from django.http import HttpResponse
from .models import Student, Subject, Result, Teacher
from django.db.models import Avg, Sum, F
from reportlab.pdfgen import canvas
import csv

from .models import (
    Student,
    Class,
    Subject,
    Result,
    School,
    Attendance,
    Teacher
)

# ----------------------------
# Home Page (Frontend)
# ----------------------------
def home(request):
    return render(request, "frontend/home.html")


# ----------------------------
# Attendance
# ----------------------------
def take_attendance(request):

    classes = Class.objects.all()
    students = Student.objects.all()

    context = {
        "classes": classes,
        "students": students
    }

    return render(request, "student_management/attendance.html", context)


# ----------------------------
# Parent Result Checker
# ----------------------------
def check_result(request, school_slug=None):

    school = None
    student = None
    results = None
    total = 0
    average = 0

    if school_slug:
        school = School.objects.get(slug=school_slug)

    if request.method == "POST":
        admission_number = request.POST.get("admission_number")
        dob = request.POST.get("date_of_birth")

        try:
            student = Student.objects.get(
                admission_number=admission_number,
                date_of_birth=dob,
                school=school
            )

            results = Result.objects.filter(student=student)

            total = sum(r.ca_score + r.exam_score for r in results)
            average = total / results.count() if results.count() > 0 else 0

        except Student.DoesNotExist:
            student = None

    return render(request, "student_management/check_result.html", {
        "school": school,
        "student": student,
        "results": results,
        "total": total,
        "average": average
    })
# ----------------------------
# School Dashboard
# ----------------------------
def school_dashboard(request, school_id):

    school = School.objects.get(id=school_id)

    total_students = Student.objects.filter(school=school).count()
    total_results = Result.objects.filter(student__school=school).count()
    total_attendance = Attendance.objects.filter(student__school=school).count()

    total_classes = Class.objects.count()
    total_subjects = Subject.objects.count()

    context = {
        "school": school,
        "total_students": total_students,
        "total_classes": total_classes,
        "total_subjects": total_subjects,
        "total_results": total_results,
        "total_attendance": total_attendance,
    }

    return render(request, "student_management/dashboard.html", context)


# ----------------------------
# Download Result PDF
# ----------------------------
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
import os


def download_result_pdf(request, student_id):

    student = Student.objects.get(id=student_id)
    results = Result.objects.filter(student=student)

    response = HttpResponse(content_type="application/pdf")
    response["Content-Disposition"] = f'attachment; filename="{student.name}_result.pdf"'

    p = canvas.Canvas(response)

    y = 800

    # -----------------------------
    # School Logo
    # -----------------------------
    if student.school.logo:
        logo_path = student.school.logo.path
        p.drawImage(logo_path, 80, y-40, width=60, height=60)

    # -----------------------------
    # School Name
    # -----------------------------
    p.setFont("Helvetica-Bold", 16)
    p.drawCentredString(300, y, student.school.name)

    y -= 40

    # -----------------------------
    # Title
    # -----------------------------
    p.setFont("Helvetica-Bold", 18)
    p.drawCentredString(300, y, "Student Report Card")

    y -= 40

    # -----------------------------
    # Student Info
    # -----------------------------
    p.setFont("Helvetica", 12)
    p.drawString(80, y, f"Name: {student.name}")
    y -= 20
    p.drawString(80, y, f"Admission Number: {student.admission_number}")
    y -= 20
    p.drawString(80, y, f"Class: {student.student_class}")

    y -= 40

    # -----------------------------
    # Table Header
    # -----------------------------
    p.setFont("Helvetica-Bold", 12)

    p.drawString(80, y, "Subject")
    p.drawString(250, y, "CA")
    p.drawString(300, y, "Exam")
    p.drawString(360, y, "Total")
    p.drawString(430, y, "Grade")

    y -= 10
    p.line(70, y, 500, y)

    y -= 20

    p.setFont("Helvetica", 12)

    total_score = 0

    for r in results:

        total = r.ca_score + r.exam_score
        grade = r.grade()

        p.drawString(80, y, r.subject.name)
        p.drawString(250, y, str(r.ca_score))
        p.drawString(300, y, str(r.exam_score))
        p.drawString(360, y, str(total))
        p.drawString(430, y, grade)

        total_score += total
        y -= 20

    average = total_score / results.count() if results.count() > 0 else 0

    y -= 30

    p.setFont("Helvetica-Bold", 12)
    p.drawString(80, y, f"Total Score: {total_score}")

    y -= 20
    p.drawString(80, y, f"Average Score: {round(average,2)}")

    y -= 40

    # -----------------------------
    # Teacher Comment
    # -----------------------------
    teacher_comment = results.first().teacher_comment if results.exists() else ""
    principal_comment = results.first().principal_comment if results.exists() else ""

    p.setFont("Helvetica", 12)
    p.drawString(80, y, f"Teacher Comment: {teacher_comment}")

    y -= 30
    p.drawString(80, y, f"Principal Comment: {principal_comment}")

    y -= 50

    # -----------------------------
    # Signatures
    # -----------------------------
    p.drawString(80, y, "Teacher Signature: __________________")

    p.drawString(350, y, "Principal Signature: __________________")

    p.showPage()
    p.save()

    return response

# ----------------------------
# Upload Result
# ----------------------------
def upload_result(request):

    teacher_id = request.session.get("teacher_id")

    if not teacher_id:
        return redirect("teacher_login")

    teacher = Teacher.objects.get(id=teacher_id)

    students = Student.objects.filter(
        student_class=teacher.assigned_class
    )

    subjects = Subject.objects.filter(
        assigned_class=teacher.assigned_class
    )

    if request.method == "POST":

        student_id = request.POST.get("student")
        subject_id = request.POST.get("subject")
        ca_score = request.POST.get("ca_score")
        exam_score = request.POST.get("exam_score")
        term = request.POST.get("term")
        session = request.POST.get("session")

        student = Student.objects.get(id=student_id)

        # 🔐 SECURITY CHECK
        if student.student_class != teacher.assigned_class:
            return HttpResponse("Unauthorized", status=403)

        subject = Subject.objects.get(id=subject_id)

        # 🔒 DUPLICATE CHECK
        existing_result = Result.objects.filter(
            student=student,
            subject=subject,
            term=term,
            session=session
        ).first()

        if existing_result:
            return render(request, "student_management/upload_result.html", {
    "students": students,
    "subjects": subjects,
    "error": "Result already exists for this student and subject!"
})
        # ✅ Create result
        Result.objects.create(
            student=student,
            subject=subject,
            ca_score=ca_score,
            exam_score=exam_score,
            term=term,
            session=session
        )

    return render(request, "student_management/upload_result.html", {
    "students": students,
    "subjects": subjects,
    "success": "Result uploaded successfully!"
})

    # ✅ THIS MUST BE INSIDE FUNCTION
    return render(request, "student_management/upload_result.html", {
        "students": students,
        "subjects": subjects
    })
# ----------------------------
# Result Dashboard
# ----------------------------
def result_dashboard(request):

    students = Student.objects.all()

    student_results = []

    for student in students:
        total = Result.objects.filter(student=student).aggregate(
            total_score=Sum(F('ca_score') + F('exam_score'))
        )['total_score'] or 0

        student_results.append({
            'student': student,
            'total_score': total
        })

    student_results = sorted(
        student_results,
        key=lambda x: x['total_score'],
        reverse=True
    )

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
def student_result(request, student_id):

    student = Student.objects.get(id=student_id)
    results = Result.objects.filter(student=student)

    total_score = sum([r.total_score() for r in results])
    average_score = total_score / results.count() if results.count() > 0 else 0

    teacher_comment = results.first().teacher_comment if results.exists() else ""
    principal_comment = results.first().principal_comment if results.exists() else ""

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
        email = request.POST.get("email")
        password = request.POST.get("password")

        print("EMAIL:", email)
        print("PASSWORD:", password)

        try:
            # ✅ Get teacher by email ONLY
            teacher = Teacher.objects.get(email=email)

            # ✅ Check password manually
            if teacher.password != password:
                raise Teacher.DoesNotExist

            # ✅ Save session
            request.session["teacher_id"] = teacher.id

            # ✅ Role-based redirect
            if teacher.role == "admin":
                return redirect("admin_dashboard")
            else:
                return redirect("teacher_dashboard")

        except Teacher.DoesNotExist:
            error = "Invalid email or password"

    return render(request, "student_management/teacher_login.html", {"error": error})
# ----------------------------
# Teacher Dashboard
# ----------------------------
from django.db.models import F, Avg, Sum

def teacher_dashboard(request):

    teacher_id = request.session.get("teacher_id")

    if not teacher_id:
        return redirect("teacher_login")

    teacher = Teacher.objects.get(id=teacher_id)

    # ✅ Filter students by teacher's class
    students = Student.objects.filter(
        student_class=teacher.assigned_class
    )

    student_count = students.count()

    classes = Class.objects.count()
    subjects = Subject.objects.count()

    # ✅ Filter results by teacher's class
    results = Result.objects.filter(
        student__student_class=teacher.assigned_class
    )

    result_count = results.count()

    # Add total field (ca + exam)
    results = results.annotate(total=F('ca_score') + F('exam_score'))

    # Average score
    average_score = results.aggregate(avg=Avg("total"))["avg"]

    # Top student
    top_student = (
        results
        .values("student__name")
        .annotate(total_sum=Sum("total"))
        .order_by("-total_sum")
        .first()
    )

    # Pass count
    pass_count = results.filter(total__gte=50).count()

    # Pass rate
    pass_rate = 0
    if result_count > 0:
        pass_rate = (pass_count / result_count) * 100

    context = {
        "teacher": teacher,
        "students": students,
        "student_count": student_count,
        "classes": classes,
        "subjects": subjects,
        "results": result_count,
        "average_score": average_score,
        "top_student": top_student,
        "pass_rate": pass_rate
    }

    return render(request, "student_management/teacher_dashboard.html", context)


# ----------------------------
# Teacher Logout
# ----------------------------
def teacher_logout(request):
    request.session.flush()
    return redirect("teacher_login")
# ----------------------------
# Teacher Students
# ----------------------------
def teacher_students(request):

    teacher_id = request.session.get("teacher_id")

    if not teacher_id:
        return redirect("teacher_login")

    teacher = Teacher.objects.get(id=teacher_id)

    students = Student.objects.filter(school=teacher.school)

    return render(request, "student_management/teacher_students.html", {
        "students": students,
        "teacher": teacher
    })

def add_comment(request, student_id):

    student = Student.objects.get(id=student_id)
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
                if not Student.objects.filter(
                    admission_number=row['admission_number'],
                    school=request.school
                ).exists():
                    Student.objects.create(
                        school=request.school,
                        name=row['name'],
                        admission_number=row['admission_number'],
                        student_class=row['class'],
                        date_of_birth=row['dob']
                    )

            return redirect('dashboard')

        except Exception as e:
            return render(request, 'student_management/upload_students.html', {
                'error': f'Error: {str(e)}'
            })

    return render(request, 'student_management/upload_students.html')


# =========================================
# 👑 ADMIN DASHBOARD
# =========================================

def admin_dashboard(request):

    teacher_id = request.session.get('teacher_id')

    if not teacher_id:
        return redirect('teacher_login')

    teacher = Teacher.objects.get(id=teacher_id)

    # Only admin allowed
    if teacher.role != 'admin':
        return redirect('teacher_dashboard')

    students = Student.objects.filter(school=teacher.school)
    teachers = Teacher.objects.filter(school=teacher.school)

    context = {
        'total_students': students.count(),
        'total_teachers': teachers.count(),
    }

    return render(request, 'student_management/admin_dashboard.html', context)

# =========================================
# ➕ ADMIN ADD STUDENT
# =========================================
def add_student(request):

    teacher_id = request.session.get('teacher_id')

    if not teacher_id:
        return redirect('teacher_login')

    teacher = Teacher.objects.get(id=teacher_id)

    # Only admin allowed
    if teacher.role != 'admin':
        return redirect('teacher_dashboard')

    classes = Class.objects.all()

    if request.method == "POST":
        name = request.POST.get('name')
        admission_number = request.POST.get('admission_number')
        student_class_id = request.POST.get('class')
        dob = request.POST.get('dob')

        student_class = Class.objects.get(id=student_class_id)

        Student.objects.create(
            school=teacher.school,
            name=name,
            admission_number=admission_number,
            student_class=student_class,
            date_of_birth=dob
        )

        return redirect('admin_dashboard')

    return render(request, 'student_management/add_student.html', {
        'classes': classes
    })


# =========================================
# ➕ ADMIN ADD TEACHER
# =========================================
def add_teacher(request):

    teacher_id = request.session.get('teacher_id')

    if not teacher_id:
        return redirect('teacher_login')

    admin = Teacher.objects.get(id=teacher_id)

    # Only admin allowed
    if admin.role != 'admin':
        return redirect('teacher_dashboard')

    if request.method == "POST":
        name = request.POST.get('name')
        email = request.POST.get('email')
        password = request.POST.get('password')

        Teacher.objects.create(
            school=admin.school,
            name=name,
            email=email,
            password=password,
            role="teacher"  # default role
        )

        return redirect('admin_dashboard')

    return render(request, 'student_management/add_teacher.html')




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

    # 📊 Fetch results for ONLY teacher's assigned class
    results = Result.objects.filter(
        student__student_class=teacher.assigned_class
    ).select_related("student", "subject")

    # 📤 Send results to template
    return render(request, "student_management/teacher_results.html", {
        "results": results
    })


# ----------------------------
# Edit Result
# ----------------------------
def edit_result(request, id):

    teacher_id = request.session.get("teacher_id")

    if not teacher_id:
        return redirect("teacher_login")

    teacher = Teacher.objects.get(id=teacher_id)

    result = Result.objects.get(id=id)

    # 🔐 Security: only allow teacher's class
    if result.student.student_class != teacher.assigned_class:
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