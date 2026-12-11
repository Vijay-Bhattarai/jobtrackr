
from datetime import timedelta

from django.shortcuts import render, redirect
from django.contrib.auth import login, logout
from django.views.decorators.http import require_POST
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from django.db.models import Count
from django.contrib import messages
from .forms import (
    UserRegistrationForm,
    UserLoginForm,
    ProfileUpdateForm,
)
from applications.models import JobApplication, Interview, FollowUp
from django.contrib.auth.forms import PasswordChangeForm
from django.contrib.auth import update_session_auth_hash

def home_view(request):
    if request.user.is_authenticated:
        return redirect("dashboard")

    return render(request, "accounts/home.html")


def register_view(request):
    if request.method == "POST":
        form = UserRegistrationForm(request.POST)

        if form.is_valid():
            form.save()
            return redirect("login")
    else:
        form = UserRegistrationForm()

    return render(
        request,
        "accounts/register.html",
        {"form": form}
    )


def login_view(request):
    if request.method == "POST":
        form = UserLoginForm(request, data=request.POST)

        if form.is_valid():
            user = form.get_user()
            login(request, user)

            return redirect("dashboard")
    else:
        form = UserLoginForm(request)

    return render(
        request,
        "accounts/login.html",
        {"form": form}
    )


@require_POST
def logout_view(request):
    logout(request)
    return redirect("login")


@login_required
def dashboard_view(request):
    # Get applications belonging to the logged-in user
    applications = JobApplication.objects.filter(user=request.user)

    # Calculate the date range for the last 7 days
    today = timezone.localdate()
    start_date = today - timedelta(days=6)

    # Count applications for each date
    activity_counts = {
        item["application_date"]: item["total"]
        for item in (
            applications
            .filter(application_date__range=[start_date, today])
            .values("application_date")
            .annotate(total=Count("id"))
        )
    }

    # Generate all 7 dates, including dates with zero applications
    activity_data = [
        {
            "application_date": (
                start_date + timedelta(days=day)
            ).isoformat(),
            "total": activity_counts.get(
                start_date + timedelta(days=day), 0
            )
        }
        for day in range(7)
    ]

    # Prepare dashboard data
    context = {
        "today": today,

        "activity_data": activity_data,

        # Application statistics
        "total_applications": applications.count(),
        "saved_count": applications.filter(status="saved").count(),
        "applied_count": applications.filter(status="applied").count(),
        "interview_count": applications.filter(status="interview").count(),
        "offer_count": applications.filter(status="offer").count(),
        "rejected_count": applications.filter(status="rejected").count(),
        "withdrawn_count": applications.filter(status="withdrawn").count(),

        # Recent applications
        "recent_applications": applications.order_by("-created_at")[:5],

        # Upcoming interviews
        "upcoming_interviews": Interview.objects.filter(
            application__user=request.user,
            interview_date__gte=today,
            status="scheduled"
        ).select_related("application").order_by(
            "interview_date",
            "interview_time"
        )[:5],

        # Upcoming and overdue follow-ups
        "upcoming_followups": FollowUp.objects.filter(
            application__user=request.user,
            is_completed=False
        ).select_related("application").order_by(
            "follow_up_date"
        )[:5],
    }

    return render(
        request,
        "accounts/dashboard.html",
        context
    )


@login_required
def settings_view(request):
    if request.method == "POST":
        form = ProfileUpdateForm(
            request.POST,
            instance=request.user
        )

        if form.is_valid():
            form.save()
            messages.success(
                request,
                "Your profile was updated successfully."
            )
            return redirect("settings")

    else:
        form = ProfileUpdateForm(instance=request.user)

    context = {
        "form": form,
        "username": request.user.username,
    }

    return render(
        request,
        "accounts/settings.html",
        context
    )


@login_required
def change_password_view(request):
    if request.method == "POST":
        form = PasswordChangeForm(
            user=request.user,
            data=request.POST
        )

        if form.is_valid():
            user = form.save()

            update_session_auth_hash(request, user)

            messages.success(
                request,
                "Your password was changed successfully."
            )

            return redirect("settings")

    else:
        form = PasswordChangeForm(user=request.user)

    return render(
        request,
        "accounts/change_password.html",
        {"form": form}
    )


@login_required
def followups_page_view(request):
    followups = (
        FollowUp.objects
        .filter(application__user=request.user)
        .select_related("application")
        .order_by("follow_up_date")
    )

    context = {
        "followups": followups,
    }

    return render(
        request,
        "applications/followups.html",
        context
    )
