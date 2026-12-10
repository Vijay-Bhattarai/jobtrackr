
from django.conf import settings
from django.db import models
from django.utils import timezone


class JobApplication(models.Model):

    class Status(models.TextChoices):
        SAVED = "saved", "Saved"
        APPLIED = "applied", "Applied"
        INTERVIEW = "interview", "Interview"
        OFFER = "offer", "Offer"
        REJECTED = "rejected", "Rejected"
        WITHDRAWN = "withdrawn", "Withdrawn"

    class Priority(models.TextChoices):
        HIGH = "high", "High"
        MEDIUM = "medium", "Medium"
        LOW = "low", "Low"

    class EmploymentType(models.TextChoices):
        FULL_TIME = "full_time", "Full-time"
        PART_TIME = "part_time", "Part-time"
        INTERNSHIP = "internship", "Internship"
        CONTRACT = "contract", "Contract"

    class Source(models.TextChoices):
        LINKEDIN = "linkedin", "LinkedIn"
        COMPANY_WEBSITE = "company_website", "Company Website"
        JOB_PORTAL = "job_portal", "Job Portal"
        REFERRAL = "referral", "Referral"
        OTHER = "other", "Other"

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="job_applications"
    )

    company = models.CharField(max_length=150)
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    original_url = models.URLField(blank=True)
    location = models.CharField(max_length=150, blank=True)

    employment_type = models.CharField(
        max_length=20,
        choices=EmploymentType.choices,
        blank=True
    )

    salary_range = models.CharField(max_length=100, blank=True)

    source = models.CharField(
        max_length=30,
        choices=Source.choices,
        default=Source.OTHER
    )

    application_date = models.DateField(default=timezone.localdate)

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.SAVED
    )

    priority = models.CharField(
        max_length=10,
        choices=Priority.choices,
        default=Priority.MEDIUM
    )

    notes = models.TextField(blank=True)
    follow_up_date = models.DateField(null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.title} at {self.company}"


class Interview(models.Model):

    class Round(models.TextChoices):
        HR = "hr", "HR"
        TECHNICAL = "technical", "Technical"
        FINAL = "final", "Final"

    class InterviewType(models.TextChoices):
        ONLINE = "online", "Online"
        ONSITE = "onsite", "On-site"
        PHONE = "phone", "Phone"

    class Status(models.TextChoices):
        SCHEDULED = "scheduled", "Scheduled"
        COMPLETED = "completed", "Completed"
        CANCELLED = "cancelled", "Cancelled"

    application = models.ForeignKey(
        JobApplication,
        on_delete=models.CASCADE,
        related_name="interviews"
    )

    round = models.CharField(
        max_length=20,
        choices=Round.choices
    )

    interview_date = models.DateField()
    interview_time = models.TimeField()

    interview_type = models.CharField(
        max_length=20,
        choices=InterviewType.choices
    )

    meeting_link = models.URLField(blank=True)
    location = models.CharField(max_length=200, blank=True)

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.SCHEDULED
    )

    notes = models.TextField(blank=True)
    feedback = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.get_round_display()} - {self.application.title}"
    
    
class FollowUp(models.Model):

    application = models.ForeignKey(
        JobApplication,
        on_delete=models.CASCADE,
        related_name="follow_ups"
    )

    follow_up_date = models.DateField()

    is_completed = models.BooleanField(default=False)

    notes = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Follow-up: {self.application.company} - {self.follow_up_date}"
    
    
    
class ApplicationActivity(models.Model):

    class ActivityType(models.TextChoices):
        CREATED = "created", "Application Created"
        STATUS_CHANGED = "status_changed", "Status Changed"
        UPDATED = "updated", "Application Updated"
        NOTE_ADDED = "note_added", "Note Added"

    application = models.ForeignKey(
        JobApplication,
        on_delete=models.CASCADE,
        related_name="activities"
    )

    activity_type = models.CharField(
        max_length=20,
        choices=ActivityType.choices
    )

    description = models.TextField(blank=True)

    old_status = models.CharField(
        max_length=20,
        choices=JobApplication.Status.choices,
        blank=True
    )

    new_status = models.CharField(
        max_length=20,
        choices=JobApplication.Status.choices,
        blank=True
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.get_activity_type_display()} - {self.application.title}"


