
from rest_framework import serializers

from .models import JobApplication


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
