
from django.shortcuts import get_object_or_404, render, redirect
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Count, Q
from django.contrib import messages
from django.views.decorators.http import require_http_methods
from django.utils import timezone

from rest_framework.pagination import PageNumberPagination
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.decorators import api_view, permission_classes

from .models import JobApplication, Interview, FollowUp, ApplicationActivity
from .forms import JobApplicationForm, InterviewForm, FollowUpForm

from .serializers import (
    JobApplicationSerializer,
    InterviewSerializer,
    FollowUpSerializer,
)


# =====================================================
# APPLICATION API
# =====================================================

class ApplicationPagination(PageNumberPagination):
    page_size = 10
    page_size_query_param = "page_size"
    max_page_size = 50


class JobApplicationListCreateAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        applications = JobApplication.objects.filter(
            user=request.user
        )

        search = request.query_params.get("search")

        if search:
            applications = applications.filter(
                Q(company__icontains=search) |
                Q(title__icontains=search)
            )

        application_status = request.query_params.get("status")

        if application_status:
            applications = applications.filter(
                status=application_status
            )

        ordering = request.query_params.get(
            "ordering",
            "-application_date"
        )

        if ordering not in ["application_date", "-application_date"]:
            ordering = "-application_date"

        applications = applications.order_by(ordering)

        paginator = ApplicationPagination()
        paginated_applications = paginator.paginate_queryset(
            applications,
            request
        )

        serializer = JobApplicationSerializer(
            paginated_applications,
            many=True
        )

        return paginator.get_paginated_response(serializer.data)

    def post(self, request):
        serializer = JobApplicationSerializer(data=request.data)

        if serializer.is_valid():
            serializer.save(user=request.user)

            return Response(
                serializer.data,
                status=status.HTTP_201_CREATED
            )

        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )


class JobApplicationDetailAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get_object(self, request, pk):
        return get_object_or_404(
            JobApplication,
            pk=pk,
            user=request.user
        )

    def get(self, request, pk):
        application = self.get_object(request, pk)
        serializer = JobApplicationSerializer(application)
        return Response(serializer.data)

    def patch(self, request, pk):
        application = self.get_object(request, pk)

        serializer = JobApplicationSerializer(
            application,
            data=request.data,
            partial=True
        )

        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)

        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )

    def delete(self, request, pk):
        application = self.get_object(request, pk)
        application.delete()

        return Response(
            status=status.HTTP_204_NO_CONTENT
        )


# =====================================================
# DASHBOARD API
# =====================================================

@api_view(["GET"])
@permission_classes([IsAuthenticated])
def dashboard_api_view(request):

    user_applications = JobApplication.objects.filter(
        user=request.user
    )

    total = user_applications.count()

    status_counts = user_applications.values("status").annotate(
        total=Count("id")
    )

    counts = {
        item["status"]: item["total"]
        for item in status_counts
    }

    data = {
        "total_applications": total,
        "saved": counts.get("saved", 0),
        "applied": counts.get("applied", 0),
        "interviews": counts.get("interview", 0),
        "offers": counts.get("offer", 0),
        "rejected": counts.get("rejected", 0),
        "withdrawn": counts.get("withdrawn", 0),
    }

    return Response(data)


# =====================================================
# INTERVIEW API
# =====================================================

class InterviewListCreateAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        interviews = Interview.objects.filter(
            application__user=request.user
        ).select_related("application")

        serializer = InterviewSerializer(interviews, many=True)
        return Response(serializer.data)

    def post(self, request):
        serializer = InterviewSerializer(data=request.data)

        if serializer.is_valid():
            application = serializer.validated_data["application"]

            if application.user != request.user:
                return Response(
                    {"detail": "You do not have permission to add an interview to this application."},
                    status=status.HTTP_403_FORBIDDEN
                )

            serializer.save()

            return Response(
                serializer.data,
                status=status.HTTP_201_CREATED
            )

        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )


class InterviewDetailAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get_object(self, request, pk):
        return get_object_or_404(
            Interview,
            pk=pk,
            application__user=request.user
        )

    def get(self, request, pk):
        interview = self.get_object(request, pk)
        serializer = InterviewSerializer(interview)
        return Response(serializer.data)

    def patch(self, request, pk):
        interview = self.get_object(request, pk)

        serializer = InterviewSerializer(
            interview,
            data=request.data,
            partial=True
        )

        if serializer.is_valid():
            application = serializer.validated_data.get(
                "application",
                interview.application
            )

            if application.user != request.user:
                return Response(
                    {"detail": "You do not have permission to move this interview to that application."},
                    status=status.HTTP_403_FORBIDDEN
                )

            serializer.save()
            return Response(serializer.data)

        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )

    def delete(self, request, pk):
        interview = self.get_object(request, pk)
        interview.delete()

        return Response(
            status=status.HTTP_204_NO_CONTENT
        )


# =====================================================
# FOLLOW-UP API
# =====================================================

class FollowUpListCreateAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        follow_ups = FollowUp.objects.filter(
            application__user=request.user
        ).select_related("application")

        serializer = FollowUpSerializer(follow_ups, many=True)
        return Response(serializer.data)

    def post(self, request):
        serializer = FollowUpSerializer(data=request.data)

        if serializer.is_valid():
            application = serializer.validated_data["application"]

            if application.user != request.user:
                return Response(
                    {"detail": "You do not have permission to add a follow-up to this application."},
                    status=status.HTTP_403_FORBIDDEN
                )

            serializer.save()

            return Response(
                serializer.data,
                status=status.HTTP_201_CREATED
            )

        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )


class FollowUpDetailAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get_object(self, request, pk):
        return get_object_or_404(
            FollowUp,
            pk=pk,
            application__user=request.user
        )

    def patch(self, request, pk):
        follow_up = self.get_object(request, pk)

        serializer = FollowUpSerializer(
            follow_up,
            data=request.data,
            partial=True
        )

        if serializer.is_valid():
            application = serializer.validated_data.get(
                "application",
                follow_up.application
            )

            if application.user != request.user:
                return Response(
                    {"detail": "You do not have permission to move this follow-up to that application."},
                    status=status.HTTP_403_FORBIDDEN
                )

            serializer.save()
            return Response(serializer.data)

        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )


# =====================================================
# APPLICATION PAGES
# =====================================================

@login_required
def my_applications_view(request):

    applications = JobApplication.objects.filter(
        user=request.user
    )

    search_query = request.GET.get("search", "")

    if search_query:
        applications = applications.filter(
            Q(company__icontains=search_query) |
            Q(title__icontains=search_query)
        )

    selected_status = request.GET.get("status", "")

    if selected_status:
        applications = applications.filter(
            status=selected_status
        )

    ordering = request.GET.get(
        "ordering",
        "-application_date"
    )

    if ordering not in ["application_date", "-application_date"]:
        ordering = "-application_date"

    applications = applications.order_by(ordering)

    paginator = Paginator(applications, 10)
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)

    context = {
        "page_obj": page_obj,
        "status_choices": JobApplication.Status.choices,
        "search_query": search_query,
        "selected_status": selected_status,
        "ordering": ordering,
    }

    return render(
        request,
        "applications/my_applications.html",
        context
    )


@login_required
def application_detail_view(request, pk):

    application = get_object_or_404(
        JobApplication,
        pk=pk,
        user=request.user
    )

    interviews = application.interviews.all().order_by(
        "interview_date",
        "interview_time"
    )

    follow_ups = application.follow_ups.all().order_by(
        "-follow_up_date"
    )

    activities = application.activities.all().order_by(
        "-created_at"
    )

    context = {
        "application": application,
        "interviews": interviews,
        "follow_ups": follow_ups,
        "activities": activities,
    }

    return render(
        request,
        "applications/application_detail.html",
        context
    )


@login_required
def edit_application_view(request, pk):

    application = get_object_or_404(
        JobApplication,
        pk=pk,
        user=request.user
    )

    if request.method == "POST":
        old_status = application.status

        form = JobApplicationForm(
            request.POST,
            instance=application
        )

        if form.is_valid():
            application = form.save()

            if old_status != application.status:
                ApplicationActivity.objects.create(
                    application=application,
                    activity_type="status_changed",
                    description=(
                        f"Status changed from "
                        f"{old_status} to {application.status}."
                    ),
                    old_status=old_status,
                    new_status=application.status
                )
            else:
                ApplicationActivity.objects.create(
                    application=application,
                    activity_type="updated",
                    description="Job application details were updated."
                )

            messages.success(
                request,
                "Job application updated successfully."
            )

            return redirect(
                "application_detail",
                pk=application.pk
            )

    else:
        form = JobApplicationForm(instance=application)

    return render(
        request,
        "applications/edit_application.html",
        {
            "form": form,
            "application": application,
        }
    )


@login_required
def delete_application_view(request, pk):

    application = get_object_or_404(
        JobApplication,
        pk=pk,
        user=request.user
    )

    if request.method == "POST":
        company = application.company
        title = application.title

        application.delete()

        messages.success(
            request,
            f'"{title}" at {company} was deleted successfully.'
        )

        return redirect("my_applications")

    return render(
        request,
        "applications/delete_application.html",
        {"application": application}
    )


@login_required
def add_application_view(request):

    if request.method == "POST":
        form = JobApplicationForm(request.POST)

        if form.is_valid():
            application = form.save(commit=False)
            application.user = request.user
            application.save()

            ApplicationActivity.objects.create(
                application=application,
                activity_type="created",
                description="Job application was created."
            )

            messages.success(
                request,
                "Job application added successfully."
            )

            return redirect(
                "application_detail",
                pk=application.pk
            )

    else:
        form = JobApplicationForm()

    return render(
        request,
        "applications/add_application.html",
        {"form": form}
    )


# =====================================================
# INTERVIEW PAGES
# =====================================================

@login_required
def add_interview_view(request, application_pk):

    application = get_object_or_404(
        JobApplication,
        pk=application_pk,
        user=request.user
    )

    if request.method == "POST":
        form = InterviewForm(request.POST)

        if form.is_valid():
            interview = form.save(commit=False)
            interview.application = application
            interview.save()

            messages.success(
                request,
                "Interview added successfully."
            )

            return redirect(
                "application_detail",
                pk=application.pk
            )

    else:
        form = InterviewForm()

    return render(
        request,
        "applications/add_interview.html",
        {
            "form": form,
            "application": application,
        }
    )


@login_required
def edit_interview_view(request, pk):

    interview = get_object_or_404(
        Interview,
        pk=pk,
        application__user=request.user
    )

    if request.method == "POST":
        form = InterviewForm(
            request.POST,
            instance=interview
        )

        if form.is_valid():
            form.save()

            messages.success(
                request,
                "Interview updated successfully."
            )

            return redirect(
                "application_detail",
                pk=interview.application.pk
            )

    else:
        form = InterviewForm(instance=interview)

    return render(
        request,
        "applications/edit_interview.html",
        {
            "form": form,
            "interview": interview,
            "application": interview.application,
        }
    )


@login_required
@require_http_methods(["GET", "POST"])
def delete_interview_view(request, pk):

    interview = get_object_or_404(
        Interview,
        pk=pk,
        application__user=request.user
    )

    application = interview.application

    if request.method == "POST":
        interview.delete()

        messages.success(
            request,
            "Interview deleted successfully."
        )

        return redirect(
            "application_detail",
            pk=application.pk
        )

    return render(
        request,
        "applications/delete_interview.html",
        {
            "interview": interview,
            "application": application,
        }
    )


@login_required
def interviews_page_view(request):

    interviews = (
        Interview.objects
        .filter(application__user=request.user)
        .select_related("application")
        .order_by("interview_date", "interview_time")
    )

    context = {
        "interviews": interviews,
    }

    return render(
        request,
        "applications/interviews.html",
        context
    )


# =====================================================
# FOLLOW-UP PAGES
# =====================================================

@login_required
def followups_page_view(request):

    today = timezone.localdate()

    user_followups = (
        FollowUp.objects
        .filter(application__user=request.user)
        .select_related("application")
    )

    upcoming_followups = user_followups.filter(
        is_completed=False,
        follow_up_date__gte=today
    ).order_by("follow_up_date")

    overdue_followups = user_followups.filter(
        is_completed=False,
        follow_up_date__lt=today
    ).order_by("follow_up_date")

    completed_followups = user_followups.filter(
        is_completed=True
    ).order_by("-follow_up_date")

    context = {
        "today": today,
        "upcoming_followups": upcoming_followups,
        "overdue_followups": overdue_followups,
        "completed_followups": completed_followups,
        "total_count": user_followups.count(),
        "upcoming_count": upcoming_followups.count(),
        "overdue_count": overdue_followups.count(),
        "completed_count": completed_followups.count(),
    }

    return render(
        request,
        "applications/followups.html",
        context
    )


@login_required
def add_followup_view(request, application_pk):

    application = get_object_or_404(
        JobApplication,
        pk=application_pk,
        user=request.user
    )

    if request.method == "POST":
        form = FollowUpForm(request.POST)

        if form.is_valid():
            followup = form.save(commit=False)
            followup.application = application
            followup.save()

            messages.success(
                request,
                "Follow-up added successfully."
            )

            return redirect(
                "application_detail",
                pk=application.pk
            )

    else:
        form = FollowUpForm()

    return render(
        request,
        "applications/add_followup.html",
        {
            "form": form,
            "application": application,
        }
    )


@login_required
def edit_followup_view(request, pk):

    followup = get_object_or_404(
        FollowUp,
        pk=pk,
        application__user=request.user
    )

    application = followup.application

    if request.method == "POST":
        form = FollowUpForm(
            request.POST,
            instance=followup
        )

        if form.is_valid():
            form.save()

            messages.success(
                request,
                "Follow-up updated successfully."
            )

            return redirect(
                "application_detail",
                pk=application.pk
            )

    else:
        form = FollowUpForm(instance=followup)

    return render(
        request,
        "applications/edit_followup.html",
        {
            "form": form,
            "followup": followup,
            "application": application,
        }
    )


@login_required
@require_http_methods(["GET", "POST"])
def delete_followup_view(request, pk):

    followup = get_object_or_404(
        FollowUp,
        pk=pk,
        application__user=request.user
    )

    application = followup.application

    if request.method == "POST":
        followup.delete()

        messages.success(
            request,
            "Follow-up deleted successfully."
        )

        return redirect(
            "application_detail",
            pk=application.pk
        )

    return render(
        request,
        "applications/delete_followup.html",
        {
            "followup": followup,
            "application": application,
        }
    )
