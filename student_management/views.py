from urllib import response

from django.shortcuts import render, redirect
from django.http import HttpResponse
from django.db.models import Avg, Sum, F
from reportlab.pdfgen import canvas
import csv

from django.utils import timezone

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
    teacher_email = request.session.get('teacher_email')

    # 🔥 Allow manual access to homepage
    if request.GET.get('view') == 'home':
        return render(request, "frontend/home.html")

    if teacher_email:
        from .models import Teacher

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
from django.shortcuts import render, redirect
from django.utils import timezone
from django.http import HttpResponse
from .models import Teacher, Student, Attendance


def take_attendance(request):

    # 🔐 Session check
    teacher_id = request.session.get("teacher_id")
    if not teacher_id:
        return redirect("teacher_login")

    # 🔐 Get teacher
    try:
        teacher = Teacher.objects.get(id=teacher_id)
    except Teacher.DoesNotExist:
        return redirect("teacher_login")

    # ✅ NEW: Get teacher's class
    teacher_class = teacher.classes.first()

    # ⚠️ If no class assigned
    if not teacher_class:
        return HttpResponse("No class assigned to this teacher yet.")

    # ✅ Get students in teacher's class
    students = Student.objects.filter(
        student_class=teacher_class
    )

    # ✅ Today's date
    today = timezone.now().date()

    # ✅ Already taken attendance (FIXED)
    taken_attendance = Attendance.objects.filter(
        date=today,
        student__student_class=teacher_class
    )

    taken_attendance_ids = taken_attendance.values_list("student_id", flat=True)

    # ✅ Handle form submission
    if request.method == "POST":
        for student in students:

            # 🔒 Skip if already marked
            if student.id in taken_attendance_ids:
                continue

            status = request.POST.get(f"status_{student.id}", "Absent")

            Attendance.objects.create(
                student=student,
                status=status,
                date=today
            )

        return redirect("take_attendance")

    context = {
        "students": students,
        "taken_attendance_ids": taken_attendance_ids,
        "teacher_class": teacher_class
    }

    return render(request, "student_management/attendance.html", context)
# ----------------------------
# Parent Result Checker
# ----------------------------
def check_result(request):

    school = None
    student = None
    results = None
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
# ----------------------------
def school_dashboard(request):

    # 🔐 PROTECTION
    school_id = request.session.get('school_id')

    if not school_id:
        return redirect('school_login')

    # ✅ Get school
    school = School.objects.get(id=school_id)

    # ✅ Filter everything by school
    total_students = Student.objects.filter(
        student_class__teacher__school=school
    ).count()

    total_classes = Class.objects.filter(
        teacher__school=school
    ).count()

    total_subjects = Subject.objects.filter(
        assigned_class__teacher__school=school
    ).count()

    total_results = Result.objects.filter(
        student__student_class__teacher__school=school
    ).count()

    total_attendance = Attendance.objects.filter(
        student__student_class__teacher__school=school
    ).count()

    # 🔥 ADD THIS BLOCK (THIS IS WHAT WAS MISSING)
    activities = [
        f"{total_students} students registered",
        f"{total_results} results uploaded",
        f"{total_attendance} attendance taken"
    ]

    # ✅ ADD activities TO context
    context = {
        "school": school,
        "total_students": total_students,
        "total_classes": total_classes,
        "total_subjects": total_subjects,
        "total_results": total_results,
        "total_attendance": total_attendance,
        "activities": activities,  # 🔥 THIS LINE FIXES YOUR UI
    }

    return render(request, "student_management/dashboard.html", context)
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
# Comments
# -----------------------------


# -----------------------------
# Signatures
# -----------------------------
# ----------------------------
# Download Result PDF
# ----------------------------
from reportlab.pdfgen import canvas
from django.http import HttpResponse
from django.shortcuts import redirect, get_object_or_404

def download_result_pdf(request, student_id):

    school_id = request.session.get('school_id')
    if not school_id:
        return redirect('school_login')

    # ✅ Get student
    student = get_object_or_404(
        Student,
        id=student_id,
        school_id=school_id
    )

    results = Result.objects.filter(student=student)

    # ✅ Get comments safely
    first_result = results.first()
    teacher_comment = first_result.teacher_comment if first_result else ""
    principal_comment = first_result.principal_comment if first_result else ""

    response = HttpResponse(content_type="application/pdf")
    response["Content-Disposition"] = f'attachment; filename="{student.name}_result.pdf"'

    p = canvas.Canvas(response)

    # 📄 PAGE SETUP
    width, height = 595, 842  # A4
    y = height - 50

    # 🏫 SCHOOL NAME
    p.setFont("Helvetica-Bold", 18)
    p.drawCentredString(width / 2, y, student.school.name)

    y -= 40

    # 👤 STUDENT INFO
    p.setFont("Helvetica", 12)
    p.drawString(50, y, f"Name: {student.name}")
    y -= 20
    p.drawString(50, y, f"Admission No: {student.admission_number}")
    y -= 20
    p.drawString(50, y, f"Class: {student.student_class}")

    y -= 40

    # 📊 HEADER
    p.setFont("Helvetica-Bold", 12)
    p.drawString(50, y, "Subject")
    p.drawString(200, y, "CA")
    p.drawString(260, y, "Exam")
    p.drawString(330, y, "Total")
    p.drawString(420, y, "Grade")

    p.line(50, y - 5, 500, y - 5)

    y -= 25

    # 📄 RESULTS
    p.setFont("Helvetica", 11)
    total_score = 0

    for r in results:
        total = r.total_score()
        total_score += total

        p.drawString(50, y, r.subject.name)
        p.drawString(200, y, str(r.ca_score))
        p.drawString(260, y, str(r.exam_score))
        p.drawString(330, y, str(total))
        p.drawString(420, y, r.grade())

        y -= 20

        if y < 100:
            p.showPage()
            y = height - 50

    # 📈 SUMMARY
    y -= 10
    p.line(50, y, 500, y)

    y -= 30

    average = total_score / results.count() if results.count() > 0 else 0

    p.setFont("Helvetica-Bold", 12)
    p.drawString(50, y, f"Total Score: {total_score}")

    y -= 20
    p.drawString(50, y, f"Average Score: {round(average, 2)}")

    # 🧑‍🏫 COMMENTS
    y -= 40

    p.setFont("Helvetica-Bold", 12)
    p.drawString(50, y, "Teacher Comment:")
    y -= 20

    p.setFont("Helvetica", 11)
    p.drawString(50, y, teacher_comment or "________________________")

    y -= 30

    p.setFont("Helvetica-Bold", 12)
    p.drawString(50, y, "Principal Comment:")
    y -= 20

    p.setFont("Helvetica", 11)
    p.drawString(50, y, principal_comment or "________________________")

    # ✅ SAVE + RETURN
    p.showPage()
    p.save()

    return response
    # =========================
    # HEADER
    # =========================
    p.setFont("Helvetica-Bold", 16)
    p.drawCentredString(300, y, student.school.name)

    y -= 40

    p.setFont("Helvetica-Bold", 18)
    p.drawCentredString(300, y, "Student Report Card")

    y -= 40

    # =========================
    # STUDENT INFO
    # =========================
    p.setFont("Helvetica", 12)
    p.drawString(80, y, f"Name: {student.name}")
    y -= 20
    p.drawString(80, y, f"Admission Number: {student.admission_number}")
    y -= 20
    p.drawString(80, y, f"Class: {student.student_class}")

    y -= 40

    # =========================
    # TABLE HEADER
    # =========================
    p.setFont("Helvetica-Bold", 12)

    x_subject = 80
    x_ca = 250
    x_exam = 300
    x_total = 360
    x_grade = 430

    row_height = 25

    # Header background
    p.setFillColorRGB(0.9, 0.9, 0.9)
    p.rect(70, y - 5, 430, row_height, fill=1)
    p.setFillColorRGB(0, 0, 0)

    p.drawString(x_subject, y, "Subject")
    p.drawString(x_ca, y, "CA")
    p.drawString(x_exam, y, "Exam")
    p.drawString(x_total, y, "Total")
    p.drawString(x_grade, y, "Grade")

    y -= row_height

    # =========================
    # TABLE BODY
    # =========================
    p.setFont("Helvetica", 11)

    total_score = 0

    for r in results:
        total = r.ca_score + r.exam_score
        grade = r.grade()

        p.drawString(x_subject, y, r.subject.name[:20])
        p.drawString(x_ca, y, str(r.ca_score))
        p.drawString(x_exam, y, str(r.exam_score))
        p.drawString(x_total, y, str(total))
        p.drawString(x_grade, y, grade)

        # Draw row box
        p.rect(70, y - 5, 430, row_height)

        total_score += total
        y -= row_height

    # =========================
    # TOTAL + AVERAGE
    # =========================
    average = total_score / results.count() if results.count() > 0 else 0

    y -= 20
    p.setFont("Helvetica-Bold", 12)
    p.drawString(80, y, f"Total Score: {total_score}")

    y -= 20
    p.drawString(80, y, f"Average Score: {round(average, 2)}")

    y -= 40

    # =========================
    # COMMENTS
    # =========================
    first_result = results.first()
    teacher_comment = first_result.teacher_comment if first_result else ""
    principal_comment = first_result.principal_comment if first_result else ""

    p.setFont("Helvetica", 12)
    p.drawString(80, y, f"Teacher Comment: {teacher_comment}")

    y -= 30
    p.drawString(80, y, f"Principal Comment: {principal_comment}")

    y -= 50

    # =========================
    # SIGNATURE
    # =========================
    p.drawString(80, y, "Teacher Signature: ____________________")
    p.drawString(350, y, "Principal Signature: ____________________")

    p.showPage()
    p.save()

    return response
# ----------------------------
# Upload Result
# ----------------------------
from django.shortcuts import render, redirect
from django.http import HttpResponse
from .models import Teacher, Student, Subject, Result, Class


def upload_result(request):

    teacher_id = request.session.get("teacher_id")

    if not teacher_id:
        return redirect("teacher_login")

    teacher = Teacher.objects.get(id=teacher_id)

    # ✅ Get teacher class
    teacher_class = Class.objects.filter(teacher=teacher).first()

    if not teacher_class:
        return HttpResponse("No class assigned to this teacher yet.")

    # ✅ Students
    students = Student.objects.filter(
        student_class=teacher_class
    )

    # ✅ Subjects
    subjects = Subject.objects.filter(
        assigned_class__teacher=teacher
    )

    # ✅ Messages
    error = None
    success = None

    if request.method == "POST":

        student_id = request.POST.get("student")
        subject_id = request.POST.get("subject")
        ca_score = request.POST.get("ca_score")
        exam_score = request.POST.get("exam_score")
        term = request.POST.get("term")
        session = request.POST.get("session")

        if not all([student_id, subject_id, ca_score, exam_score, term, session]):
            error = "All fields are required!"
        else:
            try:
                ca_score = int(ca_score)
                exam_score = int(exam_score)
            except ValueError:
                error = "Scores must be numbers!"
            else:
                if ca_score > 40 or exam_score > 60:
                    error = "CA must be ≤ 40 and Exam ≤ 60"
                else:
                    student = Student.objects.get(id=student_id)

                    if student.student_class != teacher_class:
                        return HttpResponse("Unauthorized", status=403)

                    subject = Subject.objects.get(id=subject_id)

                    existing_result = Result.objects.filter(
                        student=student,
                        subject=subject,
                        term=term,
                        session=session
                    ).first()

                    if existing_result:
                        existing_result.ca_score = ca_score
                        existing_result.exam_score = exam_score
                        existing_result.save()
                        success = "Result updated successfully!"
                    else:
                        Result.objects.create(
                            student=student,
                            subject=subject,
                            ca_score=ca_score,
                            exam_score=exam_score,
                            term=term,
                            session=session
                        )
                        success = "Result uploaded successfully!"

    return render(request, "student_management/upload_result.html", {
        "students": students,
        "subjects": subjects,
        "error": error,
        "success": success
    })
# ----------------------------
# Result Dashboard
# ----------------------------
from django.db.models import Sum, F

def result_dashboard(request):

    school_id = request.session.get('school_id')

    if not school_id:
        return redirect('school_login')

    students = Student.objects.filter(school_id=school_id)

    student_results = []

    for student in students:
        total = Result.objects.filter(student=student).aggregate(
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

    # 🔐 Get school session
    school_id = request.session.get('school_id')

    if not school_id:
        return redirect('school_login')

    # ✅ Get student using admission number
    student = get_object_or_404(
        Student,
        admission_number=student_id,
        school_id=school_id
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
        email = request.POST.get("email")
        password = request.POST.get("password")

        try:
            teacher = Teacher.objects.get(email=email)

            # 🔐 Check password
            if teacher.password != password:
                error = "Invalid password"

            else:
                # 🔒 CHECK SCHOOL APPROVAL (ADD THIS)
                if teacher.school.status != "approved":
                    error = "Your school is awaiting admin approval."

                else:
                    # ✅ SAVE SESSION
                    request.session["teacher_id"] = teacher.id
                    request.session["teacher_email"] = teacher.email
                    request.session["school_id"] = teacher.school.id

                    # ✅ Role-based redirect
                    if teacher.role == "admin":
                        return redirect("admin_dashboard")
                    else:
                        return redirect("teacher_dashboard")

        except Teacher.DoesNotExist:
            error = "Teacher not found"

    return render(request, "student_management/teacher_login.html", {"error": error})
# ----------------------------
# Teacher Dashboard
# ----------------------------
# ==========================
# 👨‍🏫 TEACHER DASHBOARD
# ==========================
from django.shortcuts import render, redirect
from .models import Teacher, Student, Subject, Class


def teacher_dashboard(request):

    # 🔐 Check login
    teacher_id = request.session.get("teacher_id")

    if not teacher_id:
        return redirect("teacher_login")

    try:
        teacher = Teacher.objects.get(id=teacher_id)
    except Teacher.DoesNotExist:
        return redirect("teacher_login")

    # 🔐 Get school
    school = teacher.school

    # ✅ Get teacher's class (CORRECT)
    teacher_class = Class.objects.filter(teacher=teacher).first()

    # ❌ If no class assigned
    if not teacher_class:
        return render(request, "student_management/teacher_dashboard.html", {
            "teacher": teacher,
            "student_count": 0,
            "subject_count": 0,
            "class_count": 0,
            "message": "No class assigned yet"
        })

    # ✅ Students (correct)
    students = Student.objects.filter(
        student_class=teacher_class,
        school=school
    )

    student_count = students.count()

    # ✅ Subjects (FINAL FIX 🔥)
    subject_count = Subject.objects.filter(
        assigned_class=teacher_class
    ).count()

    # ✅ Classes count
    class_count = Class.objects.filter(
        teacher=teacher
    ).count()

    return render(request, "student_management/teacher_dashboard.html", {
        "teacher": teacher,
        "students": students,
        "student_count": student_count,
        "subject_count": subject_count,
        "class_count": class_count,
        "teacher_class": teacher_class
    })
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

    school = teacher.school

    # ✅ LOCKED TO SCHOOL
    students = Student.objects.filter(school=school)
    teachers = Teacher.objects.filter(school=school)

    classes = Class.objects.all()
    subjects = Subject.objects.all()

    results = Result.objects.all()
    attendance = Attendance.objects.all()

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
        admission_number = request.POST.get('admission_number')
        student_class_id = request.POST.get('student_class')  # ✅ FIXED
        dob = request.POST.get('dob')

        # 🔒 Check duplicate
        if Student.objects.filter(
            admission_number=admission_number,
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
        "classes": classes
    })
# =========================================
# ➕ ADMIN ADD TEACHER
# =========================================
from django.shortcuts import render, redirect
from django.contrib import messages
from .models import School, Teacher


def add_teacher(request):

    # 🔐 Check school login
    school_id = request.session.get('school_id')

    if not school_id:
        return redirect('school_login')

    school = School.objects.get(id=school_id)

    if request.method == "POST":
        name = request.POST.get('name')
        email = request.POST.get('email')
        password = request.POST.get('password')

        # 🔒 Basic validation
        if not name or not email or not password:
            messages.error(request, "All fields are required")
            return redirect('add_teacher')

        # ❌ Duplicate email check
        if Teacher.objects.filter(email=email).exists():
            messages.error(request, "Teacher with this email already exists")
            return redirect('add_teacher')

        # ✅ Create teacher
        Teacher.objects.create(
            school=school,
            name=name,
            email=email,
            password=password,
            role="teacher"
        )

        # ✅ Success message
        messages.success(request, f"{name} added successfully!")

        return redirect('add_teacher')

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

    # ✅ NEW SYSTEM (FIX)
    teacher_class = teacher.classes.first()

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

    teacher_email = request.session.get('teacher_email')

    if not teacher_email:
        return redirect('teacher_login')

    teacher = Teacher.objects.get(email=teacher_email)

    if teacher.role != 'admin':
        return redirect('teacher_dashboard')

    students = Student.objects.filter(school=teacher.school)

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
        student.admission_number = request.POST.get('admission_number')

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
from django.shortcuts import render, redirect
from .models import School

def school_login(request):
    error = None

    if request.method == "POST":
        email = request.POST.get("email")
        password = request.POST.get("password")

        try:
            school = School.objects.get(email=email)

            if school.password != password:
                error = "Invalid password"

            elif school.status == "pending":
                error = "Your school is awaiting approval"

            elif school.status == "rejected":
                error = "Your school was rejected"

            elif school.status == "approved":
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

    school_id = request.session.get('school_id')
    if not school_id:
        return redirect('school_login')

    school = School.objects.get(id=school_id)

    teachers = Teacher.objects.filter(school=school)
    classes = Class.objects.all()

    if request.method == "POST":
        teacher_id = request.POST.get("teacher")
        class_id = request.POST.get("class")

        teacher = Teacher.objects.get(id=teacher_id)
        class_obj = Class.objects.get(id=class_id)

        class_obj.teacher = teacher
        class_obj.save()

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
def add_teacher(request):

    # 🔐 Check school login
    school_id = request.session.get('school_id')

    if not school_id:
        return redirect('school_login')

    school = School.objects.get(id=school_id)

    if request.method == "POST":
        name = request.POST.get('name')
        email = request.POST.get('email')
        password = request.POST.get('password')

        # ❌ Check duplicate email
        if Teacher.objects.filter(email=email).exists():
            messages.error(request, "Teacher with this email already exists")
            return redirect('add_teacher')

        # ✅ Create teacher
        Teacher.objects.create(
            school=school,
            name=name,
            email=email,
            password=password,
            role="teacher"
        )

        # ✅ Success message
        messages.success(request, "Teacher added successfully!")

        # 🔥 STAY ON SAME PAGE
        return redirect('add_teacher')

    return render(request, 'student_management/add_teacher.html')




# ==========================
# 🏫 ASSIGN CLASS TO TEACHER
# ==========================
from django.contrib import messages

def assign_class(request):

    # 🔐 Check school login
    school_id = request.session.get('school_id')
    if not school_id:
        return redirect('school_login')

    school = School.objects.get(id=school_id)

    # ✅ Get only this school's teachers
    teachers = Teacher.objects.filter(school=school)

    # ✅ Get all classes
    classes = Class.objects.all()

    if request.method == "POST":
        teacher_id = request.POST.get("teacher")
        class_id = request.POST.get("class")

        teacher = Teacher.objects.get(id=teacher_id)
        class_obj = Class.objects.get(id=class_id)

        # 🔥 Assign class
        class_obj.teacher = teacher
        class_obj.save()

        # ✅ Success message
        messages.success(request, "Class assigned successfully!")

        return redirect('assign_class')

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

    # 🔐 Check school login
    school_id = request.session.get('school_id')

    if not school_id:
        return redirect('school_login')

    school = School.objects.get(id=school_id)

    # ✅ Only this school's classes
    classes = Class.objects.filter(teacher__school=school)

    if request.method == "POST":
        name = request.POST.get('name')
        admission_number = request.POST.get('admission_number')
        student_class_id = request.POST.get('student_class')
        dob = request.POST.get('dob')

        # 🔒 VALIDATION
        if not all([name, admission_number, student_class_id, dob]):
            messages.error(request, "All fields are required")
            return render(request, "student_management/add_student.html", {
                "classes": classes
            })

        # 🔒 CHECK DUPLICATE
        if Student.objects.filter(
            admission_number=admission_number,
            student_class__teacher__school=school
        ).exists():
            messages.error(request, "Student with this admission number already exists")
            return render(request, "student_management/add_student.html", {
                "classes": classes
            })

        try:
            # 🔐 Get class
            student_class = Class.objects.get(
                id=student_class_id
            )

            # 🔥 Convert DOB
            dob = datetime.strptime(dob, "%Y-%m-%d").date()

            # ✅ CREATE STUDENT (FINAL FIX)
            Student.objects.create(
                school=school,   # 🔥 THIS IS THE FIX
                name=name,
                admission_number=admission_number,
                student_class=student_class,
                date_of_birth=dob
            )

            messages.success(request, "Student added successfully!")
            return redirect('add_student')

        except Class.DoesNotExist:
            messages.error(request, "Invalid class selected")

        except ValueError:
            messages.error(request, "Invalid date format")

    return render(request, "student_management/add_student.html", {
        "classes": classes
    })