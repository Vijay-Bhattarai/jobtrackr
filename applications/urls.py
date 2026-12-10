from django.urls import path
from . import views


urlpatterns = [
    path(
        "applications/",
        views.JobApplicationListCreateAPIView.as_view(),
        name="application-list-create"
    ),

    path(
        "applications/<int:pk>/",
        views.JobApplicationDetailAPIView.as_view(),
        name="application-detail"
    ),
    path(
    "dashboard/",
    views.dashboard_api_view,
    name="dashboard-api"
),
]