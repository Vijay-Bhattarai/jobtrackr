
from rest_framework import serializers

from .models import JobApplication, Interview, FollowUp


class JobApplicationSerializer(serializers.ModelSerializer):

    class Meta:
        model = JobApplication

        fields = [
            "id",
            "company",
            "title",
            "description",
            "original_url",
            "location",
            "employment_type",
            "salary_range",
            "source",
            "application_date",
            "status",
            "priority",
            "notes",
            "follow_up_date",
            "created_at",
            "updated_at",
        ]

        read_only_fields = [
            "id",
            "created_at",
            "updated_at",
        ]
class InterviewSerializer(serializers.ModelSerializer):
    class Meta:
        model = Interview
        fields = [
            "id",
            "application",
            "round",
            "interview_date",
            "interview_time",
            "interview_type",
            "meeting_link",
            "location",
            "status",
            "notes",
            "feedback",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]
        
        
class FollowUpSerializer(serializers.ModelSerializer):
    class Meta:
        model = FollowUp
        fields = [
            "id",
            "application",
            "follow_up_date",
            "is_completed",
            "notes",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]
        