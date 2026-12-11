
from django import forms
from .models import JobApplication, Interview, FollowUp


class JobApplicationForm(forms.ModelForm):

    class Meta:
        model = JobApplication

        fields = [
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
        ]

        widgets = {
            "description": forms.Textarea(attrs={"rows": 4}),
            "notes": forms.Textarea(attrs={"rows": 4}),
            "application_date": forms.DateInput(attrs={"type": "date"}),
            "follow_up_date": forms.DateInput(attrs={"type": "date"}),
        }

class InterviewForm(forms.ModelForm):

    class Meta:
        model = Interview

        fields = [
            "round",
            "interview_date",
            "interview_time",
            "interview_type",
            "meeting_link",
            "location",
            "status",
            "notes",
            "feedback",
        ]

        widgets = {
            "interview_date": forms.DateInput(attrs={"type": "date"}),
            "interview_time": forms.TimeInput(attrs={"type": "time"}),
            "notes": forms.Textarea(attrs={"rows": 3}),
            "feedback": forms.Textarea(attrs={"rows": 3}),
        }
        
        
class FollowUpForm(forms.ModelForm):
    class Meta:
        model = FollowUp

        fields = [
            "follow_up_date",
            "is_completed",
            "notes",
        ]

        widgets = {
            "follow_up_date": forms.DateInput(
                attrs={"type": "date"}
            ),
            "notes": forms.Textarea(
                attrs={"rows": 3}
            ),
        }