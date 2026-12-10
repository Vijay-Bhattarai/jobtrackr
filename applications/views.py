
from django.shortcuts import get_object_or_404
from django.db.models import Count, Q
from rest_framework.pagination import PageNumberPagination

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.decorators import api_view, permission_classes

from .models import JobApplication, Interview, FollowUp
from .serializers import (
    JobApplicationSerializer,
    InterviewSerializer,
    FollowUpSerializer,
)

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

        # Search by company or job title
        search = request.query_params.get("search")

        if search:
            applications = applications.filter(
                Q(company__icontains=search) |
                Q(title__icontains=search)
            )

        # Filter by application status
        application_status = request.query_params.get("status")

        if application_status:
            applications = applications.filter(
                status=application_status
            )

        # Sort applications by application date
        ordering = request.query_params.get(
            "ordering",
            "-application_date"
        )

        if ordering in ["application_date", "-application_date"]:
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
        serializer = JobApplicationSerializer(
            data=request.data
        )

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
        return Response(status=status.HTTP_204_NO_CONTENT)
    
    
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