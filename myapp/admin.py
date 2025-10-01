
# Register your models here.

from django.contrib import admin
from .models import InternshipForm
from django.utils.html import format_html
from django.contrib import admin
from django import forms
from .models import Assessment, AssessmentDetailedMarks
from myapp import models

class InternshipFormAdmin(admin.ModelAdmin):
    list_display = ['full_name', 'email', 'preferred_start_date', 'internship_type', 'passport_photo_tag', 'contact_number', 'college_name']
    readonly_fields = ('passport_photo_tag',)
    def linkedin_link(self, obj):
        if obj.linkedin_profile:
            return format_html('<a href="{}" target="_blank">View Profile</a>', obj.linkedin_profile)
        return "Not provided"
    
    linkedin_link.short_description = 'LinkedIn'
admin.site.register(InternshipForm, InternshipFormAdmin)



#-----assesment registration-----


# ---------- Assessment ----------
@admin.register(Assessment)
class AssessmentAdmin(admin.ModelAdmin):
    list_display = ('trainee_name', 'domain', 'assessment_number','get_total_marks', 'percentage_display', 'assessment_date')
    search_fields = ('trainee_name', 'domain', 'assessor_name', 'topics')
    list_filter = ('domain', 'assessment_date')

    def get_total_marks(self, obj):
        total = obj.detailed_marks.aggregate(total=models.Sum('total_marks'))['total'] or 0
        return total
    get_total_marks.short_description = 'Total Marks'

    def percentage_display(self, obj):
        return f"{obj.percentage} %"
    percentage_display.short_description = "Percentage"


# ---------- Assessment Detailed Marks ----------
class AssessmentDetailedMarksForm(forms.ModelForm):
    class Meta:
        model = AssessmentDetailedMarks
        fields = '__all__'

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Ensure dropdown from 0–5 for all skill fields
        for field_name in [
            'technical_skills', 'analytical_skills', 'troubleshooting',
            'verbal_communication', 'written_communication', 'collaboration',
            'time_management', 'work_ethic'
        ]:
            self.fields[field_name].widget = forms.Select(
                choices=[(i, i) for i in range(0, 6)]
            )

@admin.register(AssessmentDetailedMarks)
class AssessmentDetailedMarksAdmin(admin.ModelAdmin):
    form = AssessmentDetailedMarksForm
    list_display = ('assessment', 'assessment_number', 'assessment_date', 'total_marks')
    ordering = ('total_marks',)
    search_fields = ('assessment__trainee_name',)
    list_filter = ('assessment_number', 'assessment_date')
    