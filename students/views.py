from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from students.forms import StudentRegisterForm
from django.contrib.auth import get_user_model
from .models import CustomUser, StudentProfile, Course

User = get_user_model()

# ------------------------------
# REGISTER
# ------------------------------
def student_register(request):
    if request.method == 'POST':
        form = StudentRegisterForm(request.POST)
        if form.is_valid():
            # Save user
            user = form.save(commit=False)
            user.role = "student"
            user.set_password(form.cleaned_data['password'])
            user.save()

            # Update the auto-created profile
            profile = user.studentprofile  # this exists thanks to signal
            profile.name = form.cleaned_data.get('name', '')
            profile.save()

            messages.success(request, "Student registered successfully!")
            return redirect('login')
    else:
        form = StudentRegisterForm()

    return render(request, 'students/register.html', {'form': form})


# ------------------------------
# LOGIN
# ------------------------------
def login_view(request):
    if request.user.is_authenticated:
        return redirect('admin_dashboard' if request.user.role == "admin" else 'home')

    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            return redirect('admin_dashboard' if user.role == "admin" else "home")
        else:
            messages.error(request, "Invalid username or password")

    return render(request, "students/login.html")


# ------------------------------
# LOGOUT
# ------------------------------
def student_logout(request):
    logout(request)
    return redirect('login')


def logout_view(request):
    logout(request)
    return redirect('home')


# ------------------------------
# HOME PAGE
# ------------------------------
@login_required
def home_view(request):
    return render(request, "students/home.html")


# ------------------------------
# PROFILE VIEW
# ------------------------------
@login_required
def profile_view(request):
    profile = get_object_or_404(StudentProfile, user=request.user)
    return render(request, "students/profile.html", {"profile": profile})


# ------------------------------
# EDIT PROFILE
# ------------------------------
@login_required
def edit_profile(request):
    profile = get_object_or_404(StudentProfile, user=request.user)

    if request.method == "POST":
        profile.name = request.POST.get("name")
        dob = request.POST.get("date_of_birth")
        profile.date_of_birth = dob if dob else None

        if request.FILES.get("image"):
            profile.image = request.FILES["image"]

        profile.save()
        messages.success(request, "Profile updated successfully!")
        return redirect('profile')

    return render(request, "students/profile_edit.html", {"profile": profile})


# ------------------------------
# ADMIN DASHBOARD
# ------------------------------
@login_required
def admin_dashboard(request):
    if request.user.role != 'admin':
        return redirect('home')

    students = StudentProfile.objects.all()
    context = {
        "students": students,
        "total_students": students.count(),
        "total_courses": students.values('course').distinct().count(),
        "new_admissions": students.filter(year_of_admission=2025).count(),
    }
    return render(request, "students/admin_dashboard.html", context)


# ------------------------------
# STUDENTS LIST
# ------------------------------
@login_required
def students_list(request):
    query = request.GET.get('q', '')  
    if query:
        students = StudentProfile.objects.filter(user__username__istartswith=query)
    else:
        students = StudentProfile.objects.all()
    
    return render(request, "students/students_list.html", {"students": students, "query": query})


# ------------------------------
# ADD STUDENT
# ------------------------------
@login_required
def add_student(request):
    if request.user.role != "admin":
        return redirect("home")

    courses = Course.objects.all()  # fetch all courses dynamically

    if request.method == "POST":
        name = request.POST.get("name")
        roll_number = request.POST.get("roll_number")
        year = request.POST.get("year")
        course_id = request.POST.get("course")

        if StudentProfile.objects.filter(roll_number=roll_number).exists():
            messages.error(request, "Roll number already exists!")
            return redirect("add_student")

        # Auto-generate username
        base_username = roll_number.lower()
        username = base_username
        counter = 1
        while CustomUser.objects.filter(username=username).exists():
            username = f"{base_username}{counter}"
            counter += 1

        # Create user
        user = CustomUser.objects.create_user(
            username=username,
            email=f"{username}@gmail.com",
            password="student123",
            role="student"
        )

        # Safely get or create profile
        profile, created = StudentProfile.objects.get_or_create(user=user)
        profile.name = name
        profile.roll_number = roll_number
        profile.year_of_admission = year
        profile.course = Course.objects.get(id=course_id)
        profile.save()

        messages.success(request, "Student added successfully!")
        return redirect("students_list")

    return render(request, "students/add_student.html", {"courses": courses})


# ------------------------------
# EDIT STUDENT
# ------------------------------
@login_required
def edit_student(request, student_id):
    student_profile = get_object_or_404(StudentProfile, id=student_id)
    courses = Course.objects.all()

    if request.method == "POST":
        student_profile.name = request.POST.get("name")
        student_profile.roll_number = request.POST.get("roll_number")
        student_profile.year_of_admission = request.POST.get("year")
        course_id = request.POST.get("course")
        student_profile.course = Course.objects.get(id=course_id)
        student_profile.save()

        messages.success(request, "Student updated successfully!")
        return redirect("students_list")

    return render(request, "students/edit_student.html", {
        "student_profile": student_profile,
        "courses": courses
    })


# ------------------------------
# DELETE STUDENT
# ------------------------------
@login_required
def delete_student(request, student_id):
    student_profile = get_object_or_404(StudentProfile, id=student_id)
    user = student_profile.user
    student_profile.delete()
    user.delete()  # optional: remove linked user account
    messages.success(request, "Student deleted successfully!")
    return redirect("students_list")


# ------------------------------
# COURSES LIST
# ------------------------------
@login_required
def courses_list(request):
    if request.user.role != "admin":
        return redirect("home")
    
    courses = Course.objects.all()
    return render(request, "students/courses_list.html", {"courses": courses})


# ------------------------------
# ADD COURSE
# ------------------------------
@login_required
def add_course(request):
    if request.user.role != "admin":
        return redirect("home")
    
    if request.method == "POST":
        name = request.POST.get("name")
        description = request.POST.get("description")

        if Course.objects.filter(name=name).exists():
            messages.error(request, "Course name already exists!")
            return redirect("add_course")

        Course.objects.create(name=name, description=description)
        messages.success(request, "Course added successfully!")
        return redirect("courses_list")
    
    return render(request, "students/add_course.html")


# ------------------------------
# EDIT COURSE
# ------------------------------
@login_required
def edit_course(request, course_id):
    if request.user.role != "admin":
        return redirect("home")

    course = get_object_or_404(Course, id=course_id)

    if request.method == "POST":
        name = request.POST.get("name")
        description = request.POST.get("description")

        if Course.objects.filter(name=name).exclude(id=course.id).exists():
            messages.error(request, "Course name already exists!")
            return redirect("edit_course", course_id=course.id)

        course.name = name
        course.description = description
        course.save()
        messages.success(request, "Course updated successfully!")
        return redirect("courses_list")

    return render(request, "students/edit_course.html", {"course": course})


# ------------------------------
# DELETE COURSE
# ------------------------------
@login_required
def delete_course(request, course_id):
    if request.user.role != "admin":
        return redirect("home")
    
    course = get_object_or_404(Course, id=course_id)
    course.delete()
    messages.success(request, "Course deleted successfully!")
    return redirect("courses_list")
