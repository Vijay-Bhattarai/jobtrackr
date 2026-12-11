from django.urls import path
from . import views


urlpatterns = [
    path("applications/", views.JobApplicationListCreateAPIView.as_view(), name="application-list-create"),
    path("applications/<int:pk>/", views.JobApplicationDetailAPIView.as_view(), name="application-detail"),
    path("dashboard/", views.dashboard_api_view, name="dashboard-api"),

    path("interviews/", views.InterviewListCreateAPIView.as_view(), name="interview-list-create"),
    path("interviews/<int:pk>/", views.InterviewDetailAPIView.as_view(), name="interview-detail"),
    path("follow-ups/", views.FollowUpListCreateAPIView.as_view(), name="followup-list-create"),
    path("follow-ups/<int:pk>/", views.FollowUpDetailAPIView.as_view(), name="followup-detail"),
    path(
    "my-applications/", views.my_applications_view, name="my_applications"),
]